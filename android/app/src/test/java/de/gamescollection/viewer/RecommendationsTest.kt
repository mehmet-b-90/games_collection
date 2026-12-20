package de.gamescollection.viewer

import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test

class RecommendationsTest {
    @Test fun combinesGenreThemeOwnedPlatformAndStatusAndKeepsOfflineTitlesEligible() {
        val linked = Game(id = 1, title = "RPG", igdbId = 20, copies = listOf(GameCopy("Steam"), GameCopy("Steam")),
            genres = listOf("Role-playing (RPG)"), themes = listOf("Action"))
        val played = linked.copy(id = 2, status = PLAYED_STATUS)
        val otherPlatform = linked.copy(id = 3, copies = emptyList(), available = "Steam")
        val offline = Game(id = -1, title = "Lokaler Titel", copies = listOf(GameCopy("Steam")))
        val games = listOf(linked, played, otherPlatform, offline)
        assertEquals(games, games.recommendationMatches("", "", "", ""))
        assertEquals(listOf(linked, offline), games.recommendationMatches("", "", "Steam", "Nicht gespielt"))
        assertEquals(listOf(linked), games.recommendationMatches("Role-playing (RPG)", "Action", "Steam", "Nicht gespielt"))
        assertTrue(games.recommendationMatches("Action", "", "", "").isEmpty())
        assertTrue(games.recommendationMatches("Role-playing (RPG)", "Horror", "Steam", "Nicht gespielt").isEmpty())
        assertEquals(offline, listOf(linked, offline).recommendAnother(linked.id))
        assertNull(listOf(linked).recommendAnother(linked.id))
    }

    @Test fun savedGenresAppearOfflineWithoutChangingQueuedPayloads() {
        val game = Game(id = 1, version = 7, title = "Spiel", igdbId = 20)
        val collection = OfflineCollection("server|1", "Spieler", games = listOf(game)).changeStatus(game.id, PLAYED_STATUS)
        val queued = collection.queue.single().copy(attempted = true)
        val payload = queued.write.game.payload().toString()
        val confirmed = game.copy(genres = listOf("Shooter"), themes = listOf("Action"))
        val reopened = OfflineCollection.decode(collection.copy(games = listOf(confirmed), queue = listOf(queued)).encode())
        assertEquals(listOf("Shooter"), reopened.visible().single().genres)
        assertEquals(listOf("Action"), reopened.visible().single().themes)
        assertEquals(PLAYED_STATUS, reopened.visible().single().status)
        assertEquals(payload, reopened.queue.single().write.game.payload().toString())
        assertFalse(confirmed.payload().has("genres"))
        assertFalse(confirmed.payload().has("themes"))
        assertEquals(emptyList<String>(), Game.fromJson(game.copy(genres = emptyList()).savedJson()).genres)
        assertNull(Game.fromJson(game.savedJson()).genres)
        assertEquals(listOf("Shooter"), Game.fromJson(game.copy(genres = listOf("Action", "Shooter")).savedJson()).genres)
        val source = Game.fromIgdb(JSONObject("""{
            "id":20,"name":"Spiel","genres":[{"name":"Shooter"}],"themes":[{"name":"Action"},{"name":"Fantasy"}]
        }"""))
        assertEquals(listOf("Shooter"), source.genres)
        assertEquals(listOf("Action", "Fantasy"), source.themes)
    }
}
