package de.gamescollection.viewer

import org.json.JSONObject

data class GameAddon(val id: Long, val title: String, val kind: String, val year: Int?) {
    val description: String get() = listOfNotNull(
        if (kind == "expansion") "Erweiterung" else "DLC", year?.toString()).joinToString(" · ")

    fun json() = JSONObject().put("id", id).put("title", title).put("kind", kind)
        .put("year", year ?: JSONObject.NULL)

    companion object {
        fun fromJson(json: JSONObject) = GameAddon(json.getLong("id"), json.getString("title"),
            json.getString("kind"), if (json.isNull("year")) null else json.getInt("year"))
    }
}

internal fun addonOptions(active: List<GameAddon>, cached: List<GameAddon>?, retain: Set<Long>): List<GameAddon> =
    (active + cached.orEmpty().filter { it.id in retain }).distinctBy { it.id }
