package de.gamescollection.viewer

import org.json.JSONArray
import org.json.JSONObject
import java.util.UUID

internal fun Game.savedJson(): JSONObject = payload().put("id", id).put("version", version)
    .put("custom_cover_url", customCoverUrl)
    .put("playtime_minutes", playtimeMinutes ?: JSONObject.NULL).put("playtime_edited", playtimeEdited)
    .put("igdb_playtime", igdbPlaytime?.json() ?: JSONObject.NULL)
    .put("playstation", JSONArray(playStation.map { it.json() }))
    .put("owned_addon_ids", JSONArray(ownedAddonIds.sorted())).put("addons_edited", addonsEdited)
    .put("unassigned_addon_ids", unassignedAddonIds?.let { JSONArray(it.sorted()) } ?: JSONObject.NULL)
    .put("igdb_addons", igdbAddons?.let { JSONArray(it.map(GameAddon::json)) } ?: JSONObject.NULL)
    .put("genres", genres?.let { JSONArray(it) } ?: JSONObject.NULL)
    .put("themes", themes?.let { JSONArray(it) } ?: JSONObject.NULL)

data class PendingGameWrite(val game: Game, val deleting: Boolean = false, val key: String = UUID.randomUUID().toString()) {
    fun json(): JSONObject = JSONObject().put("game", game.savedJson()).put("deleting", deleting).put("key", key)
    companion object {
        fun restore(json: JSONObject) = PendingGameWrite(Game.fromJson(json.getJSONObject("game")),
            json.getBoolean("deleting"), UUID.fromString(json.getString("key")).toString())
    }
}

/** One account-bound draft, never the collection or login credentials. */
data class EditorState(val game: Game? = null, val editing: Boolean = false, val adding: Boolean = false,
    val open: Boolean = false, val pending: PendingGameWrite? = null) {
    fun encode(): String = JSONObject().put("game", game?.savedJson() ?: JSONObject.NULL)
        .put("editing", editing).put("adding", adding).put("open", open)
        .put("pending", pending?.json() ?: JSONObject.NULL).toString()

    companion object {
        fun restoreForOwner(value: String?, savedOwner: String?, verifiedOwner: String?): EditorState =
            if (verifiedOwner != null && verifiedOwner == savedOwner && value != null) restore(value) else EditorState()

        fun restore(value: String): EditorState = runCatching {
            val json = JSONObject(value)
            EditorState(json.optJSONObject("game")?.let(Game::fromJson), json.getBoolean("editing"),
                json.getBoolean("adding"), json.getBoolean("open"),
                json.optJSONObject("pending")?.let(PendingGameWrite::restore))
        }.getOrDefault(EditorState())
    }
}
