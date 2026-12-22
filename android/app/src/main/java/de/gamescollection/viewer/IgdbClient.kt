package de.gamescollection.viewer

import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject
import java.time.Instant
import java.time.LocalDate
import java.time.format.DateTimeFormatter
import java.time.ZoneOffset
import java.util.concurrent.TimeUnit

class IgdbException(message: String, val expired: Boolean = false) : Exception(message)

/** IGDB game_types, verified against the API on 2026-10-30; null keeps search unrestricted. */
enum class IgdbGameType(val id: Int?, val label: String) {
    ALL(null, "Alle Typen"),
    MAIN_GAME(0, "Spielevollversion"),
    DLC(1, "DLC"),
    EXPANSION(2, "Erweiterung"),
    BUNDLE(3, "Bundle"),
    STANDALONE_EXPANSION(4, "Eigenständige Erweiterung"),
    MOD(5, "Mod"),
    EPISODE(6, "Episode"),
    SEASON(7, "Season"),
    REMAKE(8, "Remake"),
    REMASTER(9, "Remaster"),
    EXPANDED_GAME(10, "Erweiterte Spielversion"),
    PORT(11, "Portierung"),
    FORK(12, "Abspaltung (Fork)"),
    PACK(13, "Paket / Add-on"),
    UPDATE(14, "Update"),
}

class IgdbCredentials(val owner: String, val clientId: String, val token: String, val expiresAt: Long) {
    fun valid(now: Long = System.currentTimeMillis()) = expiresAt - now > 60_000
    fun encode(): String = JSONObject().put("owner", owner).put("client_id", clientId)
        .put("access_token", token).put("expires_at", expiresAt).toString()
    companion object {
        fun fromServer(owner: String, json: JSONObject, requestedAt: Long): IgdbCredentials {
            val seconds = json.getLong("expires_in")
            require(seconds in 61..31_536_000)
            return IgdbCredentials(owner, json.getString("client_id"), json.getString("access_token"),
                requestedAt + seconds * 1000).also { require(it.clientId.isNotBlank() && it.token.isNotBlank()) }
        }
        fun restore(value: String?, owner: String): IgdbCredentials? = runCatching {
            val json = JSONObject(value ?: return null)
            IgdbCredentials(json.getString("owner"), json.getString("client_id"),
                json.getString("access_token"), json.getLong("expires_at")).takeIf { it.owner == owner }
        }.getOrNull()
    }
}

/** Separate client: never sends Games Collection cookies, CSRF tokens or the client secret. */
class IgdbClient internal constructor(
    private val endpoint: String = "https://api.igdb.com/v4/games",
    private val validationEndpoint: String = "https://id.twitch.tv/oauth2/validate"
) {
    private val client = OkHttpClient.Builder().followRedirects(false).followSslRedirects(false)
        .callTimeout(30, TimeUnit.SECONDS).build()

    suspend fun search(credentials: IgdbCredentials, query: String, year: String,
        gameType: IgdbGameType = IgdbGameType.ALL): List<Game> {
        return request(credentials, endpoint, queryBody(query, year, gameType)).map { json ->
            json.put("mapped_age_rating", preferredRating(json.optJSONArray("age_ratings")))
            Game.fromIgdb(json)
        }
    }

    internal suspend fun validateLocal(clientId: String, token: String): IgdbCredentials {
        check(clientId.matches(Regex("[A-Za-z0-9]{1,128}")) && token.matches(Regex("[A-Za-z0-9._~-]{1,512}"))) {
            "Prüfe die Client-ID und das App Access Token."
        }
        val started = System.currentTimeMillis()
        val response = client.newCall(Request.Builder().url(validationEndpoint)
            .header("Authorization", "OAuth $token").build()).readBody()
        if (response.code == 401) throw IgdbException(LOCAL_TOKEN_EXPIRED, true)
        if (response.code !in 200..299) throw IgdbException("Twitch konnte den IGDB-Zugang derzeit nicht prüfen.")
        val result = JSONObject(response.body)
        check(result.text("client_id") == clientId) { "Das Token gehört zu einer anderen Client-ID." }
        check(result.isNull("user_id") && result.isNull("login")) { "Verwende ein App Access Token aus dem Client-Credentials-Verfahren." }
        val credentials = IgdbCredentials.fromServer(LOCAL_OWNER, result.put("access_token", token), started)
        request(credentials, endpoint, "fields id; limit 1;")
        return credentials
    }

    internal suspend fun durations(credentials: IgdbCredentials, id: Int): IgdbDurations =
        request(credentials, endpoint.substringBeforeLast('/') + "/game_time_to_beats",
            "fields hastily,normally,completely; where game_id = $id; limit 1;")
            .firstOrNull()?.let(IgdbDurations::fromJson) ?: IgdbDurations()

    internal suspend fun addons(credentials: IgdbCredentials, id: Int): List<GameAddon> {
        val games = request(credentials, endpoint,
            "fields dlcs.name,dlcs.first_release_date,expansions.name,expansions.first_release_date; where id = $id; limit 1;")
        val game = games.firstOrNull() ?: return emptyList()
        return listOf("expansions" to "expansion", "dlcs" to "dlc").flatMap { (field, kind) ->
            game.optJSONArray(field).objects().map {
                GameAddon(it.getLong("id"), it.getString("name"), kind,
                    epochDay(it, "first_release_date")?.year)
            }
        }.distinctBy { it.id }
    }

    internal suspend fun releases(credentials: IgdbCredentials, ids: List<Int>): Map<Int, List<WishRelease>> =
        ids.chunked(100).flatMap { group ->
            val filter = group.joinToString(",")
            val fields = "platforms.name,release_dates.platform.name,release_dates.release_region.region," +
                "release_dates.date_format.format,release_dates.date,release_dates.status.name,release_dates.y,release_dates.m"
            request(credentials, endpoint, "fields $fields; where id = ($filter); limit ${group.size};")
        }.associate { it.getInt("id") to releaseOptions(it) }

    private suspend fun request(credentials: IgdbCredentials, url: String, query: String): List<JSONObject> {
        if (!credentials.valid()) throw IgdbException("Der IGDB-Zugang ist abgelaufen. Verbinde dich zum Erneuern mit deinem Server.", true)
        val response = client.newCall(Request.Builder().url(url)
            .header("Client-ID", credentials.clientId).header("Authorization", "Bearer ${credentials.token}")
            .post(query.toRequestBody("text/plain; charset=utf-8".toMediaType())).build()).readBody()
        if (response.code == 401) throw IgdbException("IGDB hat den Zugang abgelehnt. Verbinde dich zum Erneuern mit deinem Server.", true)
        if (response.code == 429) throw IgdbException("Zu viele IGDB-Anfragen. Bitte versuche es gleich erneut.")
        if (response.code !in 200..299) throw IgdbException("IGDB ist derzeit nicht verfügbar (HTTP ${response.code}).")
        return JSONArray(response.body).objects()
    }

    companion object {
        private fun epochDay(json: JSONObject, field: String): LocalDate? =
            if (json.isNull(field)) null else Instant.ofEpochSecond(json.getLong(field)).atOffset(ZoneOffset.UTC).toLocalDate()

        internal fun releaseOptions(game: JSONObject): List<WishRelease> {
            val result = game.optJSONArray("release_dates").objects().mapNotNull { release ->
                val status = release.optJSONObject("status")?.text("name").orEmpty()
                if (status.isNotEmpty() && !status.equals("Full Release", ignoreCase = true)) return@mapNotNull null
                val platform = release.optJSONObject("platform")
                val region = release.optJSONObject("release_region")?.text("region").orEmpty()
                val precision = release.optJSONObject("date_format")?.text("format").orEmpty()
                val day = if (precision == "YYYYMMDD") epochDay(release, "date") else null
                val year = release.optInt("y").takeIf { it > 0 }
                val month = release.optInt("m").takeIf { it in 1..12 }
                val label = when {
                    day != null -> day.format(DateTimeFormatter.ofPattern("dd.MM.yyyy"))
                    precision == "YYYYMM" && year != null && month != null -> "$month/$year · Tag offen"
                    precision.startsWith("YYYY") && year != null -> "$year · Tag offen"
                    else -> "Termin offen"
                }
                val description = listOf(platform?.text("name").orEmpty(), region, label)
                    .filter(String::isNotBlank).joinToString(" · ")
                WishRelease(platform?.optInt("id") ?: 0, region, description, day)
            }.sortedWith(compareBy { it.day ?: LocalDate.MAX }).distinctBy { it.platform to it.region }
            val undated = game.optJSONArray("platforms").objects().filter { platform ->
                result.none { it.platform == platform.getInt("id") }
            }.map { WishRelease(it.getInt("id"), "", "${it.text("name")} · Termin offen") }
            return (result + undated).sortedWith(compareBy(
                { !it.region.equals("Europe", true) && !it.region.equals("Worldwide", true) }, { it.description }))
        }

        fun queryBody(query: String, year: String, gameType: IgdbGameType = IgdbGameType.ALL): String {
            require(query.isNotBlank() && query.length <= 200)
            require(year.isEmpty() || year.toIntOrNull() in 1900..2100)
            val fields = "fields id,name,url,cover.image_id,first_release_date,platforms.name,involved_companies.company.name,involved_companies.developer,involved_companies.publisher,game_engines.name,age_ratings.organization.name,age_ratings.rating_category.rating,genres.name,themes.name;"
            val filters = mutableListOf<String>()
            gameType.id?.let { filters.add("game_type = $it") }
            if (query.all(Char::isDigit) && year.isEmpty()) {
                val id = query.toIntOrNull()
                require(id != null && id > 0)
                return "where " + (listOf("id = $id") + filters).joinToString(" & ") + "; $fields limit 1;"
            }
            val escaped = query.replace("\\", "\\\\").replace("\"", "\\\"")
            if (year.isNotEmpty()) {
                val start = LocalDate.of(year.toInt(), 1, 1).atStartOfDay().toEpochSecond(ZoneOffset.UTC)
                val end = LocalDate.of(year.toInt() + 1, 1, 1).atStartOfDay().toEpochSecond(ZoneOffset.UTC)
                filters.add("first_release_date >= $start & first_release_date < $end")
            }
            val where = if (filters.isEmpty()) "" else "where ${filters.joinToString(" & ")};"
            return "search \"$escaped\"; $where $fields limit 10;"
        }
        fun preferredRating(ratings: JSONArray?): String {
            for (name in listOf("USK", "PEGI")) {
                for (rating in ratings.objects()) {
                    val organization = rating.optJSONObject("organization")?.text("name")
                        ?: when (rating.optInt("organization")) { 4 -> "USK"; 2 -> "PEGI"; else -> "" }
                    val category = rating.optJSONObject("rating_category")?.text("rating").orEmpty().trim()
                    if (organization == name && category.isNotEmpty()) return "$name $category"
                }
            }
            return ""
        }
    }
}
