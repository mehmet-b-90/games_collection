package de.gamescollection.viewer

import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test
import java.time.LocalDate

class LocalCollectionTest {
    private val addon = GameAddon(77, "Erweiterung", "expansion", 2024)
    private val played = Game(title = "Spiel", status = PLAYED_STATUS, rating = 0, igdbId = 12,
        igdbUrl = "https://www.igdb.com/games/spiel", playtimeMinutes = 90, playtimeEdited = true,
        customCoverEdit = "/9j/2Q==", igdbPlaytime = IgdbDurations(hastily = 3600),
        copies = listOf(GameCopy("Steam", ownedAddonIds = setOf(addon.id))), igdbAddons = listOf(addon),
        themes = listOf("Action"))

    @Test fun savesEditsAndDeletesWithoutAnOutbox() {
        val created = newLocalCollection().writeLocally(played, deleting = false)
        val first = created.games.single()
        assertTrue(first.id > 0)
        val changed = created.writeLocally(first.copy(status = "Abgebrochen", playtimeMinutes = null), deleting = false)
        val restored = OfflineCollection.decode(changed.encode())
        assertEquals(90, restored.visible().single().playtimeMinutes)
        assertEquals(played.customCoverEdit, restored.games.single().customCoverEdit)
        assertTrue(restored.queue.isEmpty())
        val deleted = restored.writeLocally(first, deleting = true)
        val second = deleted.writeLocally(Game(title = "Neu"), deleting = false)
        assertTrue(second.games.single().id > first.id)
        assertTrue(second.queue.isEmpty())
    }

    @Test fun keepsCopyAddonsWhenChangingStatusAndRemovesAnExplicitlyResetCover() {
        val created = newLocalCollection().writeLocally(played, deleting = false)
        val game = created.games.single()
        val copies = game.withCopies(game.ownedCopies + GameCopy("Steam", ownedAddonIds = emptySet()))
        val changed = created.writeLocally(copies.copy(customCoverEdit = ""), deleting = false)
        val restored = OfflineCollection.decode(changed.encode()).games.single()
        assertNull(restored.customCoverEdit)
        assertEquals(listOf(setOf(addon.id), emptySet<Long>()), restored.ownedCopies.map { it.ownedAddonIds })
        assertEquals(listOf(addon), restored.igdbAddons)
    }

    @Test fun backupRoundTripKeepsWishesCoversAndPersonalData() {
        val day = LocalDate.of(2027, 1, 15)
        val wish = LocalWish(Game(title = "Wunsch", igdbId = 45),
            WishRelease(6, "Europe", "PC · Europe · 15.01.2027", day), day.minusDays(1), seen = false)
        val collection = newLocalCollection().writeLocally(played.withCopies(played.ownedCopies), deleting = false)
            .copy(localWishes = listOf(wish))
        val backup = LocalBackup.encode(collection)
        assertFalse(JSONObject(backup.decodeToString()).has("queue"))
        assertFalse(JSONObject(backup.decodeToString()).has("owner"))
        assertEquals(collection, LocalBackup.read(backup.inputStream()))
        assertEquals(collection, OfflineCollection.decode(collection.encode()))
        assertTrue(wish.entry(confirmed = true, today = day).notifyRelease)
        assertFalse(wish.entry(confirmed = false, today = day).notifyRelease)
        assertFalse(wish.copy(seen = true).entry(confirmed = true, today = day).notifyRelease)
    }

    @Test fun rejectsUnsupportedOrUnexpectedBackupDataAndDuplicateLinks() {
        val collection = newLocalCollection().writeLocally(played, deleting = false)
        assertThrows(IllegalStateException::class.java) { collection.writeLocally(played, deleting = false) }
        val strangeCover = collection.games.single().copy(cover = "http://example.test/cover.jpg")
        val backup = LocalBackup.encode(collection.copy(games = listOf(strangeCover)))
        assertThrows(IllegalArgumentException::class.java) { LocalBackup.read(backup.inputStream()) }
        val version = JSONObject(LocalBackup.encode(collection).decodeToString()).put("version", 10)
        assertThrows(IllegalArgumentException::class.java) { LocalBackup.read(version.toString().byteInputStream()) }
        assertThrows(IllegalStateException::class.java) {
            LocalBackup.encode(collection.copy(owner = "https://server.example/|1"))
        }
    }
}
