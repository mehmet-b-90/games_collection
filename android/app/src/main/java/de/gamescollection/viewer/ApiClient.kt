package de.gamescollection.viewer

import android.content.Context
import coil.ImageLoader
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext
import okhttp3.Cookie
import okhttp3.CookieJar
import okhttp3.HttpUrl
import okhttp3.HttpUrl.Companion.toHttpUrl
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject
import java.io.IOException
import java.util.concurrent.TimeUnit
import javax.net.ssl.SSLException

class ApiException(val status: Int, message: String) : IOException(message)
internal class TotpRequired : IOException()

class ServerCookies(private val base: HttpUrl, private val persistence: CookiePersistence) : CookieJar {
    private val entries = mutableListOf<Cookie>()
    init {
        entries.addAll(persistence.read().mapNotNull { Cookie.parse(base, it) }
            .filter { it.persistent && it.expiresAt > System.currentTimeMillis() && it.matches(base) })
    }
    @Synchronized override fun saveFromResponse(url: HttpUrl, cookies: List<Cookie>) {
        if (!ServerAddress.sameOrigin(base.toString(), url.toString())) return
        cookies.forEach { fresh ->
            entries.removeAll { it.name == fresh.name && it.domain == fresh.domain && it.path == fresh.path }
            if (fresh.expiresAt > System.currentTimeMillis()) entries.add(fresh)
        }
        persistence.write(entries.filter { it.persistent && it.expiresAt > System.currentTimeMillis() }.map { it.toString() })
    }
    @Synchronized override fun loadForRequest(url: HttpUrl): List<Cookie> =
        if (!ServerAddress.sameOrigin(base.toString(), url.toString())) emptyList()
        else entries.filter { it.expiresAt > System.currentTimeMillis() && it.matches(url) }

    @Synchronized fun clear() { entries.clear(); persistence.write(emptyList()) }
}

/** A single ViewModel serializes session-changing operations. */
class ApiClient private constructor(
    val server: String,
    persistence: CookiePersistence,
    certificate: String?,
    previous: ApiClient?
) {
    companion object {
        suspend fun create(
            server: String,
            persistence: CookiePersistence,
            certificate: String? = null,
            previous: ApiClient? = null
        ): ApiClient = withContext(Dispatchers.IO) { ApiClient(server, persistence, certificate, previous) }
    }
    private val base = server.toHttpUrl()
    private val cookies: ServerCookies = previous?.takeIf { it.server == server }?.cookies
        ?: ServerCookies(base, persistence)
    private val client = OkHttpClient.Builder().cookieJar(cookies)
        .connectTimeout(15, TimeUnit.SECONDS).readTimeout(25, TimeUnit.SECONDS)
        .callTimeout(40, TimeUnit.SECONDS).followRedirects(false).followSslRedirects(false)
        .retryOnConnectionFailure(false)
        .apply { if (certificate != null) ServerCertificate.configure(this, server, certificate) }
        .build()
    private val playStationReadClient by lazy {
        client.newBuilder().readTimeout(50, TimeUnit.SECONDS).callTimeout(55, TimeUnit.SECONDS).build()
    }
    private var csrf = ""
    private var idempotentWrites = false

    private var supportsGameCopies = false

    var supportsCustomCovers = false
        private set

    private var supportsGamePlaytime = false
    private var supportsGameAddons = false
    var supportsCopyAddons = false
        private set

    internal fun coverLoader(context: Context) = ImageLoader.Builder(context)
        .okHttpClient { client }
        .build()

    fun clearSession() {
        cookies.clear()
        csrf = ""
        readCapabilities(null)
    }

    private fun readCapabilities(capabilities: JSONObject?) {
        idempotentWrites = capabilities?.optBoolean("idempotent_game_writes") == true
        supportsCustomCovers = capabilities?.optBoolean("custom_covers") == true
        supportsGameCopies = capabilities?.optBoolean("game_copies") == true
        supportsGamePlaytime = capabilities?.optBoolean("game_playtime") == true
        supportsGameAddons = capabilities?.optBoolean("game_addons") == true
        supportsCopyAddons = capabilities?.optBoolean("game_copy_addons") == true
    }

    suspend fun session(): JSONObject {
        val value = JSONObject(request("GET", "/api/session"))
        if (value.optInt("api_version") != 1 || value.optString("csrf_token").isEmpty()) {
            throw ApiException(426, "Der Server unterstützt diese App noch nicht. Bitte aktualisiere Games Collection.")
        }
        csrf = value.getString("csrf_token")
        readCapabilities(value.optJSONObject("capabilities"))
        return value
    }
    suspend fun login(username: String, password: String, remember: Boolean): JSONObject {
        if (csrf.isEmpty()) session()
        return acceptLogin(request("POST", "/api/session", JSONObject()
            .put("username", username).put("password", password).put("remember", remember)))
    }
    private fun acceptLogin(body: String): JSONObject {
        val result = JSONObject(body)
        csrf = result.getString("csrf_token")
        readCapabilities(result.optJSONObject("capabilities"))
        return result
    }
    internal suspend fun loginTotp(code: String): JSONObject = acceptLogin(request("POST", "/api/session/totp",
        JSONObject().put("code", code)))
    internal suspend fun cancelTotpLogin() {
        acceptLogin(request("DELETE", "/api/session/totp"))
    }
    internal suspend fun totpStatus(): JSONObject = JSONObject(request("GET", "/api/account/security"))
    internal suspend fun changeTotp(payload: JSONObject): JSONObject =
        JSONObject(request("POST", "/api/account/security/totp", payload)).also { result ->
            result.text("csrf_token").takeIf { it.isNotEmpty() }?.let { csrf = it }
        }
    internal suspend fun changePassword(current: String, password: String, confirmation: String) {
        request("PUT", "/api/account", JSONObject().put("current_password", current)
            .put("new_password", password).put("new_password_confirm", confirmation))
    }
    suspend fun logout() {
        try { request("DELETE", "/api/session") } finally { clearSession() }
    }
    suspend fun igdbCredentials(): JSONObject = JSONObject(request("POST", "/api/igdb-token", JSONObject()))
    internal suspend fun steamStatus(): SteamStatus {
        val result = JSONObject(request("GET", "/api/steam"))
        val path = result.text("browser_path")
        val url = if (path.startsWith("/steam?ticket=")) base.resolve(path) else null
        val browserUrl = url?.takeIf { ServerAddress.sameOrigin(server, it.toString()) }?.toString()
        return SteamStatus(result.getBoolean("enabled"), result.optJSONObject("account")?.getString("display_name"), browserUrl)
    }

    internal suspend fun unlinkSteam() { request("DELETE", "/api/steam") }

    internal suspend fun steamPreview(): SteamPreview {
        val result = JSONObject(request("POST", "/api/steam/preview"))
        return SteamPreview(result.getString("preview_id"), result.getString("account_name"),
            result.getJSONArray("games").objects().map(SteamImportGame::parse))
    }

    internal suspend fun importSteam(preview: SteamPreview, selected: Set<Long>): Int =
        JSONObject(request("POST", "/api/steam/import", JSONObject().put("preview_id", preview.id)
            .put("app_ids", JSONArray(selected.sorted())))).getInt("imported")

    suspend fun wishes() = JSONObject(request("GET", "/api/wishlist?client=android"))
        .getJSONArray("items").objects().map { item -> WishEntry(Game.fromIgdb(item.getJSONObject("game")),
            WishRelease.parse(item.getJSONObject("release")), item.getBoolean("notify"), item.getBoolean("stale"),
            item.getBoolean("released")) }
    suspend fun wishOptions(id: Int) = JSONObject(request("GET", "/api/wishlist/$id/options"))
        .getJSONArray("options").objects().map(WishRelease::parse)
    suspend fun saveWish(id: Int, release: WishRelease) {
        request("PUT", "/api/wishlist/$id", JSONObject().put("platform", release.platform).put("region", release.region))
    }
    suspend fun removeWish(id: Int) { request("DELETE", "/api/wishlist/$id", JSONObject()) }
    suspend fun seenWish(id: Int) { request("POST", "/api/wishlist/$id/seen", JSONObject().put("client", "android")) }
    suspend fun discover(): DiscoveryFeed = DiscoveryFeed.fromJson(JSONObject(request("GET", "/api/discover")))
    suspend fun friends(): List<Friend> = JSONObject(request("GET", "/api/friends"))
        .getJSONArray("friends").objects().map(Friend::fromJson)
    suspend fun inviteFriend(username: String) { request("POST", "/api/friends", JSONObject().put("username", username)) }
    suspend fun acceptFriend(id: Int) { request("PUT", "/api/friends/$id", JSONObject()) }
    suspend fun removeFriend(id: Int) { request("DELETE", "/api/friends/$id", JSONObject()) }
    suspend fun friendLibrary(id: Int): FriendLibrary = FriendLibrary.fromJson(JSONObject(request("GET", "/api/friends/$id/games")))
    suspend fun saveGameDefaults(values: GameDefaults): GameDefaults = GameDefaults.fromJson(
        JSONObject(request("PUT", "/api/account/game-defaults", values.json())))
    internal suspend fun saveProfileAvatar(change: AvatarChange): AccountAvatar = AccountAvatar.fromJson(
        JSONObject(request("PUT", "/api/account/avatar", change.json())))
    suspend fun collection(): JSONObject = JSONObject(request("GET", "/api/games"))
    internal suspend fun refreshCollectionGenres(backfill: Boolean): String = JSONObject(
        request("POST", "/api/games/genres/refresh", JSONObject().put("backfill", backfill))).getString("state")
    private fun requirePlayStationTransport() {
        check(base.isHttps || base.host in setOf("localhost", "127.0.0.1", "::1")) {
            "Für PlayStation ist HTTPS erforderlich."
        }
    }

    internal suspend fun playStationPreview(code: String): PlayStationPreview {
        requirePlayStationTransport()
        return PlayStationPreview.parse(JSONObject(request("POST", "/api/playstation/preview", JSONObject().put("npsso", code))))
    }

    internal suspend fun refreshPlayStationTrophies(code: String?): PlayStationTrophyRefresh {
        requirePlayStationTransport()
        val body = JSONObject()
        code?.let { body.put("npsso", it) }
        return PlayStationTrophyRefresh.parse(JSONObject(request("POST", "/api/playstation/trophies/refresh", body)))
    }

    internal suspend fun importPlayStation(preview: PlayStationPreview, selected: Set<Int>, replace: Set<Int>): Int =
        JSONObject(request("POST", "/api/playstation/import", JSONObject().put("preview_id", preview.id)
            .put("selected", JSONArray(selected.sorted())).put("replace", JSONArray(replace.sorted())))).getInt("imported")

    internal suspend fun playStationTrophies(gameId: Int, platform: String, id: String): List<PlayStationTrophy> {
        check(platform in setOf("PS4", "PS5") && id.matches(Regex("NPWR[0-9]{5,8}_[0-9]{2}")))
        return JSONObject(request("GET", "/api/playstation/games/$gameId/trophies/$platform/$id"))
            .getJSONArray("trophies").objects().map(PlayStationTrophy::parse)
    }
    suspend fun igdbPlaytime(id: Int): IgdbDurations =
        IgdbDurations.fromJson(JSONObject(request("GET", "/api/igdb/playtime/$id")))
    suspend fun igdbAddons(id: Int): List<GameAddon> = JSONObject(request("GET", "/api/igdb/addons/$id"))
        .getJSONArray("addons").objects().map(GameAddon::fromJson)

    suspend fun save(game: Game, operationKey: String) {
        requireIdempotency()
        requireGameWriteSupport(game)
        request(if (game.id == 0) "POST" else "PUT",
            if (game.id == 0) "/api/games" else "/api/games/${game.id}", game.payload(), operationKey = operationKey)
    }
    fun requireGameWriteSupport(game: Game) {
        if (game.copies != null && !supportsGameCopies) throw ApiException(426, "Bitte aktualisiere den Server für die Verwaltung einzelner Exemplare. Deine lokalen Änderungen bleiben erhalten.")
        if (game.writesPlaytime && !supportsGamePlaytime) throw ApiException(426, "Bitte aktualisiere den Server, damit eigene Spielzeiten gespeichert werden können.")
        if (game.addonsEdited && !supportsGameAddons) throw ApiException(426, "Bitte aktualisiere den Server, damit DLC-Besitz gespeichert werden kann. Deine lokalen Änderungen bleiben erhalten.")
        if (game.writesCopyAddons && !supportsCopyAddons) throw ApiException(426,
            "Bitte aktualisiere den Server, damit DLCs je Exemplar gespeichert werden können. Deine lokalen Änderungen bleiben erhalten.")
    }
    suspend fun delete(game: Game, operationKey: String) {
        requireIdempotency()
        request("DELETE", "/api/games/${game.id}", operationKey = operationKey)
    }
    private suspend fun requireIdempotency() {
        if (!idempotentWrites) session()
        if (!idempotentWrites) throw ApiException(426,
            "Bitte aktualisiere den Server, damit Spieländerungen sicher wiederholt werden können.")
    }
    suspend fun search(query: String, year: String): List<Game> = JSONArray(request("POST", "/api/search",
        JSONObject().put("query", query).put("release_year", year.ifEmpty { null } ?: JSONObject.NULL))).objects().map(Game::fromIgdb)

    private suspend fun readResponse(request: Request): HttpResult {
        val transport = when (request.url.encodedPath) {
            "/api/playstation/preview", "/api/playstation/trophies/refresh" -> playStationReadClient
            else -> client
        }
        var retries = 0
        while (true) {
            try {
                return transport.newCall(request).readBody()
            } catch (error: IOException) {
                // A brief network transition or closed pooled socket must not immediately
                // strand the collection offline. Never replay writes or TLS failures.
                // Incomplete HTTP bodies also arrive as IOExceptions (ProtocolException).
                if (request.method != "GET" || error is SSLException || retries >= 2) throw error
                delay(if (retries++ == 0) 500L else 1500L)
            }
        }
    }

    private suspend fun request(method: String, path: String, data: JSONObject? = null, retryCsrf: Boolean = true, operationKey: String? = null): String {
        val url = base.resolve(path) ?: throw IOException("Ungültige Serveradresse.")
        check(ServerAddress.sameOrigin(server, url.toString()))
        val builder = Request.Builder().url(url).header("Accept", "application/json")
        if (operationKey != null) builder.header("Idempotency-Key", operationKey)
        if (method != "GET") builder.header("X-CSRFToken", csrf).header("Referer", server)
        builder.method(method, if (method == "GET") null else (data?.toString() ?: "{}").toRequestBody("application/json; charset=utf-8".toMediaType()))
        val response = readResponse(builder.build())
        val body = response.body
        if (response.csrfError && retryCsrf && method != "GET") {
            session()
            return request(method, path, data, false, operationKey)
        }
        if (response.code in 300..399) throw ApiException(response.code,
            "Der Server leitet die Anfrage um. Prüfe HTTPS und die vollständige Serveradresse.")
        if (response.code !in 200..299) {
            val error = runCatching { JSONObject(body) }.getOrNull()
            if (method == "POST" && path == "/api/session" && response.code == 403 && error?.optString("code") == "totp_required") {
                csrf = error.getString("csrf_token")
                throw TotpRequired()
            }
            val message = error?.text("error")?.takeIf { it.isNotEmpty() }
            throw ApiException(response.code, message ?: if (response.code == 404) "API nicht gefunden. Bitte aktualisiere den Games-Collection-Server." else "Der Server antwortet mit HTTP ${response.code}.")
        }
        if (response.contentType?.contains("application/json") != true) {
            throw ApiException(502, "Keine gültige API-Antwort. Der Ausgang der Anfrage ist möglicherweise unklar.")
        }
        return body
    }
}
