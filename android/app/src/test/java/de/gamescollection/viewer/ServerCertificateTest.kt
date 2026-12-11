package de.gamescollection.viewer

import kotlinx.coroutines.runBlocking
import okhttp3.mockwebserver.MockResponse
import okhttp3.mockwebserver.MockWebServer
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder
import java.io.File
import java.security.KeyStore
import java.security.cert.CertificateExpiredException
import java.util.Base64
import javax.net.ssl.KeyManagerFactory
import javax.net.ssl.SSLContext
import javax.net.ssl.SSLException
import javax.net.ssl.SSLHandshakeException

class ServerCertificateTest {
    @get:Rule val files = TemporaryFolder()

    private val cookies = object : CookiePersistence {
        override fun read() = emptyList<String>()
        override fun write(cookies: List<String>) {}
    }

    @Test fun trustsOnlyTheSelectedCertificateAndChecksHostname() = runBlocking {
        val keys = serverKeys("server")
        val certificate = keys.getCertificate("test").encoded
        val pem = "-----BEGIN CERTIFICATE-----\n" + Base64.getMimeEncoder().encodeToString(certificate) +
            "\n-----END CERTIFICATE-----\n"
        val selected = pem.byteInputStream().use(ServerCertificate::read)
        assertEquals(selected, certificate.inputStream().use(ServerCertificate::read))
        val unrelated = serverKeys("other").getCertificate("test").encoded.inputStream().use(ServerCertificate::read)
        val keyManagers = KeyManagerFactory.getInstance(KeyManagerFactory.getDefaultAlgorithm()).apply {
            init(keys, "test-password".toCharArray())
        }
        val tls = SSLContext.getInstance("TLS").apply { init(keyManagers.keyManagers, null, null) }
        MockWebServer().use { server ->
            server.useHttps(tls.socketFactory, false)
            server.enqueue(MockResponse().setHeader("Content-Type", "application/json")
                .setBody("""{"api_version":1,"csrf_token":"token","capabilities":{"idempotent_game_writes":true}}"""))
            val hostOrigin = server.url("/").newBuilder().host("localhost").build()
            val ipOrigin = hostOrigin.newBuilder().host("127.0.0.1").build()
            assertTrue(runCatching { ApiClient.create(hostOrigin.toString(), cookies).session() }.exceptionOrNull() is SSLException)
            val wrongCa = runCatching { ApiClient.create(hostOrigin.toString(), cookies, unrelated).session() }
                .exceptionOrNull() as SSLException
            assertTrue(ServerCertificate.connectionError(wrongCa, true).startsWith("Die Zertifikatskette"))
            val wrongHost = runCatching { ApiClient.create(ipOrigin.toString(), cookies, selected).session() }
                .exceptionOrNull() as SSLException
            assertTrue(ServerCertificate.connectionError(wrongHost, true).startsWith("Die eingegebene Serveradresse"))
            assertEquals("token", ApiClient.create(hostOrigin.toString(), cookies, selected).session().getString("csrf_token"))
            assertEquals(1, server.requestCount)
        }
    }

    @Test fun rejectsExpiredCertificateOnImport() {
        val expired = serverKeys("expired", "-3650d").getCertificate("test").encoded
        assertTrue(runCatching { expired.inputStream().use(ServerCertificate::read) }
            .exceptionOrNull() is CertificateExpiredException)
    }

    @Test fun distinguishesTlsAlertsFromCertificateValidityErrors() {
        val tlsAlert = SSLHandshakeException("Received fatal alert: internal_error")
        val expiredCert = SSLHandshakeException("Certificate rejected").apply {
            initCause(CertificateExpiredException())
        }
        assertTrue(ServerCertificate.connectionError(tlsAlert, true).startsWith("Die TLS-Aushandlung"))
        assertTrue(ServerCertificate.connectionError(expiredCert, true).contains("abgelaufen"))
    }

    private fun serverKeys(name: String, start: String = "-1d"): KeyStore {
        val path = File(files.root, "$name.p12")
        val keytool = File(System.getProperty("java.home"), "bin/keytool").absolutePath
        val process = ProcessBuilder(keytool, "-genkeypair", "-alias", "test", "-keyalg", "EC",
            "-dname", "CN=localhost", "-ext", "SAN=DNS:localhost", "-startdate", start, "-validity", "30",
            "-keystore", path.absolutePath, "-storetype", "PKCS12", "-storepass", "test-password")
            .redirectErrorStream(true).start()
        val output = process.inputStream.bufferedReader().use { it.readText() }
        assertEquals(output, 0, process.waitFor())
        return KeyStore.getInstance("PKCS12").apply {
            path.inputStream().use { load(it, "test-password".toCharArray()) }
        }
    }
}
