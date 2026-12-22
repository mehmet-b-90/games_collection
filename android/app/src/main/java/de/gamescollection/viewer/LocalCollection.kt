package de.gamescollection.viewer

import okhttp3.HttpUrl.Companion.toHttpUrlOrNull
import org.json.JSONArray
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.io.InputStream
import java.time.LocalDate
import java.util.Base64

internal const val LOCAL_OWNER = "standalone"
internal const val LOCAL_TOKEN_MISSING = "IGDB-Zugang noch nicht eingerichtet."
internal const val LOCAL_TOKEN_EXPIRED = "IGDB-Zugang abgelaufen oder ungültig. Ersetze das Token unter Einstellungen → IGDB-Zugang."

internal val LOCAL_PLATFORMS = listOf(
    "Amazon Games", "Battle.net", "EA app", "Epic Games Store", "GOG.com", "Game Boy",
    "Game Boy Advance", "Game Boy Color", "GameCube", "Nintendo 3DS", "Nintendo 64 (N64)",
    "Nintendo DS", "Nintendo Entertainment System (NES)", "PlayStation 4", "PlayStation 5",
    "Rockstar Games Launcher", "Sega Dreamcast", "Sega Game Gear", "Sega Master System",
    "Sega Mega CD", "Sega Mega Drive", "Steam", "Super Nintendo Entertainment System (SNES)",
    "Switch", "Switch 2", "Ubisoft Connect", "Wii", "Wii U", "XBOX One", "XBOX PC", "XBOX Series"
).sortedWith(String.CASE_INSENSITIVE_ORDER)

internal fun newLocalCollection() = OfflineCollection(LOCAL_OWNER, "Lokale Sammlung", platforms = LOCAL_PLATFORMS)

internal fun OfflineCollection.writeLocally(game: Game, deleting: Boolean): OfflineCollection {
    check(owner == LOCAL_OWNER && queue.isEmpty())
    val previous = games.firstOrNull { it.id == game.id }
    check(game.id == 0 || previous != null) { "Dieser Titel ist nicht mehr in deiner Sammlung." }
    if (deleting) return copy(games = games.filterNot { it.id == game.id })
    check(game.igdbId == null || games.none { it.id != game.id && it.igdbId == game.igdbId }) {
        "Dieser IGDB-Titel ist bereits in deiner Sammlung."
    }
    check(game.id != 0 || nextId > Int.MIN_VALUE) { "Es können keine weiteren Titel gespeichert werden." }
    val id = if (game.id == 0) -nextId else game.id
    val existingMetadata = previous?.takeIf { it.igdbId == game.igdbId }
    val current = game.copy(
        id = id, customCoverEdit = game.customCoverEdit?.takeIf(String::isNotEmpty),
        playtimeMinutes = if (game.status == PLAYED_STATUS) game.playtimeMinutes else previous?.playtimeMinutes,
        igdbPlaytime = game.igdbPlaytime ?: existingMetadata?.igdbPlaytime,
        igdbAddons = game.igdbAddons ?: existingMetadata?.igdbAddons,
        playtimeEdited = false, addonsEdited = false, clearCopyAddons = false,
        unassignedAddonIds = game.pendingAddonIds.takeIf { it.isNotEmpty() },
        copies = game.ownedCopies.map { it.copy(resolveUnassignedAddons = false) }
    )
    val updated = if (previous == null) games + current else games.map { if (it.id == id) current else it }
    return copy(games = updated, nextId = if (previous == null) nextId - 1 else nextId)
}

data class LocalWish(val game: Game, val release: WishRelease, val created: LocalDate, val seen: Boolean) {
    internal fun json() = JSONObject().put("game", game.savedJson()).put("release", release.localJson())
        .put("created", created.toString()).put("seen", seen)

    internal fun entry(confirmed: Boolean, today: LocalDate): WishEntry {
        val day = release.day
        return WishEntry(game, release, confirmed && !seen && day != null && day in created..today,
            stale = !confirmed && day != null, released = day != null && day <= today)
    }

    companion object {
        internal fun fromJson(json: JSONObject) = LocalWish(Game.fromJson(json.getJSONObject("game")),
            WishRelease.fromLocalJson(json.getJSONObject("release")), LocalDate.parse(json.getString("created")),
            json.getBoolean("seen"))
    }
}

internal object LocalBackup {
    private const val FORMAT = "games-collection-android-local"
    private const val MAX_BYTES = 32 * 1024 * 1024
    private const val MAX_COVER_CHARS = 64 * 1024

    fun encode(value: OfflineCollection): ByteArray {
        check(value.owner == LOCAL_OWNER && value.queue.isEmpty())
        val result = JSONObject().put("format", FORMAT).put("version", 1)
            .put("games", JSONArray(value.games.map(Game::savedJson)))
            .put("wishes", JSONArray(value.localWishes.map(LocalWish::json)))
            .toString().toByteArray(Charsets.UTF_8)
        check(result.size <= MAX_BYTES) { "Die Sicherung überschreitet 32 MiB." }
        return result
    }

    fun read(input: InputStream): OfflineCollection {
        val output = ByteArrayOutputStream()
        val buffer = ByteArray(8192)
        while (true) {
            val count = input.read(buffer)
            if (count < 0) break
            require(count <= MAX_BYTES - output.size()) { "Die Sicherung überschreitet 32 MiB." }
            output.write(buffer, 0, count)
        }
        val json = JSONObject(output.toString("UTF-8"))
        require(json.getString("format") == FORMAT && json.getInt("version") == 1)
        val games = json.getJSONArray("games").objects().map(Game::fromJson).onEach(::validateGame)
        val wishes = json.getJSONArray("wishes").objects().map(LocalWish::fromJson).onEach {
            validateGame(it.game)
            require(it.game.igdbId != null && it.game.id == 0 && it.release.platform >= 0)
        }
        require(games.all { it.id in 1 until Int.MAX_VALUE - 1 } && games.distinctBy { it.id }.size == games.size)
        val linked = games.mapNotNull { it.igdbId }
        require(linked.toSet().size == linked.size && wishes.distinctBy { it.game.igdbId }.size == wishes.size)
        return newLocalCollection().copy(games = games, localWishes = wishes, nextId = -(games.maxOfOrNull { it.id } ?: 0) - 1)
    }

    private fun validateGame(game: Game) {
        require(game.title.isNotBlank() && game.title.length <= 200 && game.status in GAME_STATUSES)
        require(game.rating == null || game.rating in 0..10)
        require(game.playtimeMinutes == null || game.playtimeMinutes in 0..59_999_999)
        require(game.igdbId == null || game.igdbId > 0)
        require(game.ownedCopies.size <= 100 && game.ownedCopies.all {
            it.platform in LOCAL_PLATFORMS && it.format in listOf("Digital", "Physisch") && it.edition.length <= 80
        })
        require(game.playStation.isEmpty() && game.customCoverUrl.isEmpty())
        require(game.cover.isEmpty() || game.cover.isHttpsHost("images.igdb.com"))
        require(game.igdbUrl.isEmpty() || game.igdbUrl.isHttpsHost("www.igdb.com") || game.igdbUrl.isHttpsHost("igdb.com"))
        game.customCoverEdit?.takeIf(String::isNotEmpty)?.let { image ->
            require(image.length <= MAX_COVER_CHARS)
            val bytes = Base64.getDecoder().decode(image)
            require(bytes.size >= 4 && bytes[0] == 0xFF.toByte() && bytes[1] == 0xD8.toByte())
        }
    }

    private fun String.isHttpsHost(host: String) = toHttpUrlOrNull()?.let {
        it.isHttps && it.port == 443 && it.host == host && it.username.isEmpty() && it.password.isEmpty()
    } == true
}
