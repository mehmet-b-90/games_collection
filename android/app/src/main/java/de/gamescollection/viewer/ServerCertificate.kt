package de.gamescollection.viewer

import android.annotation.SuppressLint
import okhttp3.OkHttpClient
import java.io.ByteArrayOutputStream
import java.io.InputStream
import java.security.KeyStore
import java.security.cert.CertPathBuilderException
import java.security.cert.CertPathValidatorException
import java.security.cert.CertificateException
import java.security.cert.CertificateExpiredException
import java.security.cert.CertificateFactory
import java.security.cert.CertificateNotYetValidException
import java.security.cert.X509Certificate
import java.util.Base64
import javax.net.ssl.SSLContext
import javax.net.ssl.SSLException
import javax.net.ssl.SSLPeerUnverifiedException
import javax.net.ssl.TrustManagerFactory
import javax.net.ssl.X509TrustManager

internal object ServerCertificate {
    fun read(input: InputStream): String {
        val output = ByteArrayOutputStream()
        val buffer = ByteArray(4096)
        while (true) {
            val count = input.read(buffer)
            if (count < 0) break
            require(output.size() + count <= 32 * 1024) { "Die Zertifikatsdatei ist zu groß." }
            output.write(buffer, 0, count)
        }
        val data = output.toByteArray().inputStream()
        val certificate = parse(data)
        require(data.readBytes().all { it.toInt().toChar().isWhitespace() }) {
            "Wähle eine Datei mit genau einem öffentlichen X.509-Zertifikat."
        }
        certificate.checkValidity()
        return Base64.getEncoder().encodeToString(certificate.encoded)
    }

    // The platform trust manager still validates the chain against the imported anchor.
    // The wrapper adds checks because trust anchors can be exempt from expiry and CA checks.
    @SuppressLint("CustomX509TrustManager")
    fun configure(builder: OkHttpClient.Builder, server: String, encoded: String) {
        require(server.startsWith("https://"))
        val certificate = parse(Base64.getDecoder().decode(encoded).inputStream())
        val anchors = KeyStore.getInstance(KeyStore.getDefaultType()).apply {
            load(null, null)
            setCertificateEntry("server", certificate)
        }
        val factory = TrustManagerFactory.getInstance(TrustManagerFactory.getDefaultAlgorithm())
        factory.init(anchors)
        val delegate = factory.trustManagers.filterIsInstance<X509TrustManager>().single()
        val trust = object : X509TrustManager by delegate {
            override fun checkServerTrusted(chain: Array<X509Certificate>, authType: String) {
                certificate.checkValidity()
                val leaf = chain.firstOrNull() ?: throw CertificateException("Missing server certificate")
                leaf.checkValidity()
                if (certificate.basicConstraints < 0 && leaf != certificate) {
                    throw CertificateException("Unexpected server certificate")
                }
                delegate.checkServerTrusted(chain, authType)
            }
        }
        val tls = SSLContext.getInstance("TLS").apply { init(null, arrayOf(trust), null) }
        builder.sslSocketFactory(tls.socketFactory, trust).addInterceptor { chain ->
            require(ServerAddress.sameOrigin(server, chain.request().url.toString()))
            chain.proceed(chain.request())
        }
    }

    fun connectionError(error: SSLException, customCertificate: Boolean): String {
        val causes = generateSequence<Throwable>(error) { it.cause }.take(12).toList()
        val reasons = causes.filterIsInstance<CertPathValidatorException>().map { it.reason }
        return when {
            causes.any { it is CertificateExpiredException } ||
                CertPathValidatorException.BasicReason.EXPIRED in reasons ->
                "Ein Zertifikat der HTTPS-Verbindung ist abgelaufen. Prüfe die Gerätezeit und die Zertifikate am Server."
            causes.any { it is CertificateNotYetValidException } ||
                CertPathValidatorException.BasicReason.NOT_YET_VALID in reasons ->
                "Ein Zertifikat der HTTPS-Verbindung ist noch nicht gültig. Prüfe die Gerätezeit und die Zertifikate am Server."
            error is SSLPeerUnverifiedException && error.message?.startsWith("Hostname ") == true ->
                "Die eingegebene Serveradresse stimmt nicht mit dem HTTPS-Zertifikat überein. Verwende den im Zertifikat eingetragenen Namen oder die dort eingetragene IP-Adresse."
            causes.any { it is CertificateException || it is CertPathBuilderException || it is CertPathValidatorException || it is SSLPeerUnverifiedException } ->
                if (customCertificate)
                    "Die Zertifikatskette des Servers passt nicht zum ausgewählten Zertifikat oder ist unvollständig. Wähle das öffentliche Stammzertifikat der verwendeten CA."
                else
                    "Android vertraut der Zertifikatskette des Servers nicht. Für eine private CA kannst du im Serverdialog „Eigenes Zertifikat zulassen“ wählen."
            else ->
                "Die TLS-Aushandlung ist fehlgeschlagen. Prüfe den HTTPS-Port und die TLS-Konfiguration des Servers."
        }
    }

    private fun parse(input: InputStream): X509Certificate =
        CertificateFactory.getInstance("X.509").generateCertificate(input) as X509Certificate
}
