package de.gamescollection.viewer

import kotlinx.coroutines.runBlocking
import okhttp3.Cookie
import okhttp3.HttpUrl.Companion.toHttpUrl
import okhttp3.mockwebserver.MockResponse
import okhttp3.mockwebserver.MockWebServer
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test

class NativeClientTest {
    private class MemoryCookies : CookiePersistence {
        var values = emptyList<String>()
        override fun read() = values
        override fun write(cookies: List<String>) { values = cookies }
    }

    @Test fun platformFilteringIsExactAndUnratedGamesDoNotMatchMinimum() {
        val steam = Game(title = "Test", platforms = listOf("Steam"), rating = 0)
        assertTrue(CollectionFilter(platform = "Steam", minimumRating = 0).matches(steam))
        assertFalse(CollectionFilter(platform = "Steam").matches(steam.copy(platforms = listOf("Steam Deck"))))
        assertFalse(CollectionFilter(minimumRating = 0).matches(steam.copy(rating = null)))
        assertTrue(CollectionFilter(query = "massive").matches(steam.copy(developer = "Massive Entertainment")))
    }

    @Test fun updatesCarryVersionButCreatesNeverDo() {
        val game = Game(id = 22, version = 7, title = "Test", platforms = listOf("Steam"), rating = null)
        assertEquals(7, game.payload().getInt("version"))
        assertTrue(game.payload().isNull("rating"))
        assertFalse(game.copy(id = 0).payload().has("version"))
        val server = game.payload().put("id", game.id)
        assertEquals(game, Game.fromJson(server))
    }

    @Test fun cookiesAreOriginBoundAndOnlyPersistentCookiesSurviveRestart() {
        val base = "https://games.example.org/".toHttpUrl()
        val persistence = MemoryCookies()
        val jar = ServerCookies(base, persistence)
        jar.saveFromResponse(base, listOf(Cookie.parse(base, "session=private; Path=/; Secure")!!,
            Cookie.parse(base, "remember_token=persistent; Max-Age=600; Path=/; Secure")!!))
        assertEquals(2, jar.loadForRequest(base).size)
        assertEquals(1, persistence.values.size)
        assertTrue(jar.loadForRequest("https://other.example.org/".toHttpUrl()).isEmpty())
        assertTrue(jar.loadForRequest("http://games.example.org/".toHttpUrl()).isEmpty())
        assertEquals("remember_token", ServerCookies(base, persistence).loadForRequest(base).single().name)
        jar.clear()
        assertTrue(persistence.values.isEmpty())
    }

    @Test fun csrfFailuresRefreshAndRetryOnceWithNewToken() = runBlocking {
        MockWebServer().use { server ->
            server.enqueue(json("""{"api_version":1,"csrf_token":"old","authenticated":false}"""))
            server.enqueue(json("""{"error":"CSRF"}""").setResponseCode(400).addHeader("X-CSRF-Error", "1"))
            server.enqueue(json("""{"api_version":1,"csrf_token":"new","authenticated":false}"""))
            server.enqueue(json("""{"csrf_token":"signed-in","authenticated":true}"""))
            val api = ApiClient.create(server.url("/").toString(), MemoryCookies())
            api.session()
            api.login("Tester", "password", false)
            assertEquals("GET", server.takeRequest().method)
            val failed = server.takeRequest()
            assertEquals("old", failed.getHeader("X-CSRFToken"))
            assertEquals(server.url("/").toString(), failed.getHeader("Referer"))
            assertEquals("GET", server.takeRequest().method)
            val retry = server.takeRequest()
            assertEquals("new", retry.getHeader("X-CSRFToken"))
            assertEquals("Tester", JSONObject(retry.body.readUtf8()).getString("username"))
        }
    }

    @Test fun totpChallengeRotatesCsrfAndCompletesLoginWithoutResendingThePassword() = runBlocking {
        MockWebServer().use { server ->
            server.enqueue(json("""{"api_version":1,"csrf_token":"initial","authenticated":false}"""))
            server.enqueue(json("""{"error":"Code erforderlich","code":"totp_required","csrf_token":"challenge"}""")
                .setResponseCode(403))
            server.enqueue(json("""{"csrf_token":"complete","authenticated":true}"""))
            val api = ApiClient.create(server.url("/").toString(), MemoryCookies())
            assertThrows(TotpRequired::class.java) { runBlocking { api.login("Tester", "password", true) } }
            assertTrue(api.loginTotp("123456").getBoolean("authenticated"))
            assertEquals("/api/session", server.takeRequest().path)
            assertEquals("initial", server.takeRequest().getHeader("X-CSRFToken"))
            val second = server.takeRequest()
            assertEquals("/api/session/totp", second.path)
            assertEquals("challenge", second.getHeader("X-CSRFToken"))
            assertEquals("""{"code":"123456"}""", second.body.readUtf8())
        }
    }

    @Test fun loginWaitMessageIsShownWithoutRetryingTheRequest() = runBlocking {
        MockWebServer().use { server ->
            server.enqueue(json("""{"api_version":1,"csrf_token":"login-token","authenticated":false}"""))
            val message = "Zu viele fehlgeschlagene Anmeldeversuche. Bitte warte 5 Sekunden und versuche es erneut."
            server.enqueue(json(JSONObject().put("error", message).toString())
                .setResponseCode(429).addHeader("Retry-After", "5"))
            val api = ApiClient.create(server.url("/").toString(), MemoryCookies())
            val error = assertThrows(ApiException::class.java) { runBlocking { api.login("Tester", "wrong", false) } }
            assertEquals(429, error.status)
            assertEquals(message, error.message)
            assertEquals(2, server.requestCount)
        }
    }

    @Test fun redirectsAreNotFollowedAndConflictsRemainVisible() = runBlocking {
        MockWebServer().use { server ->
            val api = ApiClient.create(server.url("/").toString(), MemoryCookies())
            server.enqueue(MockResponse().setResponseCode(302).addHeader("Location", "https://example.org/"))
            val redirect = assertThrows(ApiException::class.java) { runBlocking { api.session() } }
            assertEquals(302, redirect.status)
            assertEquals(1, server.requestCount)
            server.enqueue(json("""{"api_version":1,"csrf_token":"token","capabilities":{"idempotent_game_writes":true}}"""))
            api.session()
            server.enqueue(json("""{"error":"Zwischenzeitlich geändert"}""").setResponseCode(409))
            val conflict = assertThrows(ApiException::class.java) { runBlocking { api.save(Game(id = 1, title = "Test", version = 1), "00000000-0000-4000-8000-000000000001") } }
            assertEquals(409, conflict.status)
            assertEquals("Zwischenzeitlich geändert", conflict.message)
        }
    }

    @Test fun friendshipTransportPreservesConsentCsrfAndReadOnlyLibrary() = runBlocking {
        MockWebServer().use { server ->
            server.enqueue(json("""{"api_version":1,"csrf_token":"social-token","authenticated":true}"""))
            val api = ApiClient.create(server.url("/").toString(), MemoryCookies())
            api.session()
            server.takeRequest()
            server.enqueue(json("""{"friends":[{"id":7,"username":"Friend","status":"pending","incoming":true}]}"""))
            assertTrue(api.friends().single().incoming)
            assertEquals("/api/friends", server.takeRequest().path)
            server.enqueue(json("""{"status":"accepted"}"""))
            api.acceptFriend(7)
            val accepted = server.takeRequest()
            assertEquals("PUT", accepted.method)
            assertEquals("/api/friends/7", accepted.path)
            assertEquals("social-token", accepted.getHeader("X-CSRFToken"))
            assertEquals(0, JSONObject(accepted.body.readUtf8()).length())
            server.enqueue(json("""{"user":{"id":7,"username":"Friend"},"games":[{
                "id":42,"version":3,"title":"Shared game","rating":0,"owned_platform":"Steam",
                "status":"Gespielt","format":"Digital"}]}"""))
            val library = api.friendLibrary(7)
            assertEquals("Friend", library.username)
            assertEquals(0, library.games.single().rating)
            assertEquals(listOf("Steam"), library.games.single().platforms)
            val read = server.takeRequest()
            assertEquals("GET", read.method)
            assertEquals("/api/friends/7/games", read.path)
            server.enqueue(json("""{"error":"Diese Sammlung ist nicht freigegeben."}""").setResponseCode(403))
            val revoked = assertThrows(ApiException::class.java) { runBlocking { api.friendLibrary(7) } }
            assertEquals(403, revoked.status)
            assertEquals(5, server.requestCount)
        }
    }

    @Test fun playStationReimportShowsEnrichmentAndKeepsItInOfflineCollection() = runBlocking {
        MockWebServer().use { server ->
            val api = ApiClient.create(server.url("/").toString(), MemoryCookies())
            server.enqueue(json("""{"api_version":1,"csrf_token":"token","authenticated":true}"""))
            api.session()
            server.takeRequest()
            val row = JSONObject("""{
                "id":1,"title":"Outlast 2","platforms":["PlayStation 4"],"add_platforms":[],
                "can_import":true,"minutes":90,"previous_minutes":30,
                "existing":true,"refresh_trophies":false,"igdb_match":false
            }""")
            fun preview() = json("""{
                "preview_id":"test-preview","account_name":"Test","games":[$row],"warnings":[],"skipped":0
            }""")
            val code = "n".repeat(64)
            server.enqueue(preview())
            assertEquals("Vorhandenes Exemplar", api.playStationPreview(code).games.single().action)
            assertEquals("/api/playstation/preview", server.takeRequest().path)
            row.put("add_cover", true)
            row.put("add_metadata", true)
            row.put("igdb_match", true)
            server.enqueue(preview())
            val preview = api.playStationPreview(code)
            assertEquals("Vorhandenes Exemplar · Cover ergänzen · IGDB-Daten ergänzen", preview.games.single().action)
            val selection = PlayStationImportState(preview = preview, selected = setOf(1))
            server.takeRequest()
            server.enqueue(json("""{"imported":1}"""))
            assertEquals(1, api.importPlayStation(preview, selection.selected, selection.replacements))
            val request = server.takeRequest()
            assertEquals("/api/playstation/import", request.path)
            assertEquals(0, JSONObject(request.body.readUtf8()).getJSONArray("replace").length())

            val cover = "https://image.api.playstation.com/vulcan/ap/rnd/cover.jpg"
            server.enqueue(json("""{"platforms":["PlayStation 4"],"games":[{
                "id":42,"version":2,"title":"Outlast 2","cover_url":"$cover","playtime_minutes":30,
                "igdb_id":25332,"release_date":"2017","developer":"Red Barrels",
                "copies":[{"platform":"PlayStation 4","format":"Digital","edition":""}]
            }]}"""))
            val game = Game.fromJson(api.collection().getJSONArray("games").getJSONObject(0))
            val offline = OfflineCollection("test-owner", "Test", listOf(game), listOf("PlayStation 4"))
            val restored = OfflineCollection.decode(offline.encode()).visible().single()
            assertEquals(42, restored.id)
            assertEquals(cover, restored.cover)
            assertEquals(25332, restored.igdbId)
            assertEquals("2017", restored.release)
            assertEquals("Red Barrels", restored.developer)
            assertEquals(1, restored.ownedCopies.size)
            assertEquals(30, restored.playtimeMinutes)
        }
    }

    private fun json(body: String) = MockResponse().setHeader("Content-Type", "application/json").setBody(body)
}
