package de.gamescollection.viewer

import org.junit.Assert.*
import org.junit.Test

class OfflineCollectionTest {
    private val game = Game(id = 12, version = 3, title = "Original", platforms = listOf("PC"))
    private val collection = OfflineCollection("https://server/|7", "User", listOf(game), listOf("PC"))

    @Test fun statusChangePreservesOtherEditsAndSurvivesRestart() {
        val edited = collection.enqueue(game.copy(title = "Lokaler Titel", rating = 0), false)
        val changed = edited.changeStatus(game.id, "Gespielt")
        val restored = OfflineCollection.decode(changed.encode())
        assertEquals(listOf(game.copy(title = "Lokaler Titel", rating = 0, status = "Gespielt")), restored.visible())
        assertEquals(1, restored.queue.size)
        assertEquals(3, restored.queue.single().write.game.version)
        assertEquals(changed.queue.single().write.key, restored.queue.single().write.key)
        assertSame(restored, restored.changeStatus(game.id, "Gespielt"))
    }

    @Test fun statusChangeOfLocalCreationKeepsOneCreate() {
        val created = collection.enqueue(Game(title = "Neu"), false)
        val localId = created.visible().last().id
        val changed = created.changeStatus(localId, "Abgebrochen")
        assertEquals(localId, changed.queue.single().localId)
        assertEquals(0, changed.queue.single().write.game.id)
        assertEquals("Abgebrochen", changed.visible().last().status)
        assertEquals(created.nextId, changed.nextId)
    }

    @Test fun statusChangeCannotReplaceAttemptedWrite() {
        val queued = collection.enqueue(game.copy(status = "Gespielt"), false)
        val attempted = queued.copy(queue = queued.queue.map { it.copy(attempted = true) })
        assertThrows(IllegalStateException::class.java) { attempted.changeStatus(game.id, "Abgebrochen") }
        assertEquals(queued.queue.single().write, attempted.queue.single().write)
        assertThrows(IllegalArgumentException::class.java) { collection.changeStatus(game.id, "Ungültig") }
        assertThrows(IllegalStateException::class.java) { collection.changeStatus(999, "Gespielt") }
    }

    @Test fun coverEditsRoundTripThroughDraftAndQueue() {
        val saved = game.copy(customCoverUrl = "/api/games/12/cover/example")
        assertFalse(saved.payload().has("custom_cover"))
        assertFalse(saved.payload().has("custom_cover_url"))
        for (edit in listOf("aW1hZ2U=", "")) {
            val changed = saved.copy(customCoverEdit = edit)
            val draft = EditorState(game = changed, editing = true, open = true)
            assertEquals(draft, EditorState.restore(draft.encode()))
            val queued = collection.enqueue(changed, false)
            val restored = OfflineCollection.decode(queued.encode()).queue.single().write
            assertEquals(queued.queue.single().write, restored)
            val payload = restored.game.payload()
            assertTrue(payload.has("custom_cover"))
            if (edit.isEmpty()) assertTrue(payload.isNull("custom_cover"))
            else assertEquals(edit, payload.getString("custom_cover"))
        }
    }

    @Test fun playtimeEditsPreserveExplicitClearsAndAttemptedPayloadsAfterRestart() {
        val played = game.copy(status = PLAYED_STATUS, playtimeMinutes = 95)
        val saved = collection.copy(games = listOf(played))
        assertFalse(played.payload().has("playtime_minutes"))
        val edited = played.copy(playtimeMinutes = 125, playtimeEdited = true)
        assertEquals(125, edited.payload().getInt("playtime_minutes"))
        val cleared = edited.copy(playtimeMinutes = null)
        val queued = saved.enqueue(cleared, false)
        val attempted = queued.copy(queue = queued.queue.map { it.copy(attempted = true) })
        val restored = OfflineCollection.decode(attempted.encode())
        assertEquals(attempted, restored)
        val payload = restored.queue.single().write.game.payload()
        assertTrue(payload.has("playtime_minutes"))
        assertTrue(payload.isNull("playtime_minutes"))
        val statusChanged = saved.enqueue(edited, false).changeStatus(played.id, "Abgebrochen")
        assertEquals(95, statusChanged.visible().single().playtimeMinutes)
        assertFalse(statusChanged.queue.single().write.game.payload().has("playtime_minutes"))
    }

    @Test fun igdbDurationsSurviveOfflineAndDoNotChangeTheWritePayload() {
        val original = game.copy(igdbId = 1942)
        val queued = collection.copy(games = listOf(original)).enqueue(original.copy(title = "Geändert"), false)
        val durations = IgdbDurations(hastily = 3600, completely = 8000)
        val updated = queued.copy(games = listOf(original.copy(igdbPlaytime = durations)))
        for (values in listOf(durations, IgdbDurations(), null)) {
            val current = updated.copy(games = updated.games.map { it.copy(igdbPlaytime = values) })
            val restored = OfflineCollection.decode(current.encode())
            assertEquals(values, restored.visible().single().igdbPlaytime)
            assertEquals("Geändert", restored.visible().single().title)
            assertEquals(queued.queue.single().write.game.payload().toString(),
                restored.queue.single().write.game.payload().toString())
            assertFalse(restored.visible().single().payload().has("igdb_playtime"))
        }
    }

    @Test fun explicitAddonClearSurvivesProcessRestartAndPreservesWirePayload() {
        val addon = GameAddon(12, "Blood and Wine", "expansion", 2016)
        val original = game.copy(igdbId = 1942, igdbAddons = listOf(addon), ownedAddonIds = setOf(addon.id))
        val edited = original.copy(ownedAddonIds = emptySet(), addonsEdited = true)
        val draft = EditorState(game = edited, editing = true, open = true)
        assertEquals(draft, EditorState.restore(draft.encode()))
        assertFalse(original.payload().has("owned_addon_ids"))
        val queued = collection.copy(games = listOf(original)).enqueue(edited, false)
        val attempted = queued.copy(queue = queued.queue.map { it.copy(attempted = true) })
        val restored = OfflineCollection.decode(attempted.encode())
        assertEquals(attempted, restored)
        assertEquals(emptySet<Long>(), restored.visible().single().ownedAddonIds)
        assertEquals(0, restored.queue.single().write.game.payload().getJSONArray("owned_addon_ids").length())
        assertFalse(restored.queue.single().write.game.payload().has("igdb_addons"))
    }

    @Test fun linkingAManualGameKeepsItsCollectionDataAndPersistsTheDlcChoice() {
        val original = game.copy(status = PLAYED_STATUS, rating = 9, playtimeMinutes = 120)
            .withCopies(listOf(GameCopy("Steam")))
        val igdb = Game(title = "IGDB-Titel", igdbId = 1942, igdbUrl = "https://www.igdb.com/games/example")
        val linked = original.withIgdbLink(igdb)
        assertEquals(original.copy(igdbId = igdb.igdbId, igdbUrl = igdb.igdbUrl), linked)
        assertEquals(linked, linked.withIgdbLink(igdb.copy(igdbId = 2000)))
        val addon = GameAddon(12, "Blood and Wine", "expansion", 2016)
        val draft = linked.copy(igdbAddons = listOf(addon), ownedAddonIds = setOf(addon.id), addonsEdited = true)
        val queued = collection.copy(games = listOf(original)).enqueue(draft, false)
        val restored = OfflineCollection.decode(queued.encode())
        assertEquals(draft, restored.visible().single())
        val payload = restored.queue.single().write.game.payload()
        assertEquals(1942, payload.getInt("igdb_id"))
        assertEquals(12L, payload.getJSONArray("owned_addon_ids").getLong(0))
        assertFalse(payload.has("playtime_minutes"))
    }

    @Test fun legacyPendingEditKeepsServerDlcSelectionWithoutAddingItToTheRequest() {
        val legacy = game.copy(igdbId = 1942)
        val queued = collection.copy(games = listOf(legacy)).enqueue(legacy.copy(title = "Neuer Titel"), false)
        val addon = GameAddon(12, "Zusatz", "dlc", null)
        val updated = queued.copy(games = listOf(legacy.copy(igdbAddons = listOf(addon), ownedAddonIds = setOf(addon.id))))
        val restored = OfflineCollection.decode(updated.encode())
        assertEquals(setOf(addon.id), restored.visible().single().ownedAddonIds)
        assertEquals(listOf(addon), restored.visible().single().igdbAddons)
        assertEquals(queued.queue.single().write.game.payload().toString(),
            restored.queue.single().write.game.payload().toString())
        assertFalse(restored.queue.single().write.game.payload().has("owned_addon_ids"))
    }

    @Test fun firstCopyCanDeclineMigratedDlcAndKeepsThatDecisionOffline() {
        val prior = game.copy(igdbId = 1942, copies = emptyList(), unassignedAddonIds = setOf(12L))
        assertEquals(setOf(12L), prior.offeredAddonIds(-1))
        val first = GameCopy("Steam", ownedAddonIds = emptySet(), resolveUnassignedAddons = true)
        val second = GameCopy("Steam", ownedAddonIds = setOf(13L))
        val draft = prior.withCopies(listOf(first, second))
        val queued = collection.copy(games = listOf(prior)).enqueue(draft, false)
        val restored = OfflineCollection.decode(queued.encode())
        assertEquals(listOf(first, second), restored.visible().single().ownedCopies)
        assertTrue(restored.visible().single().offeredAddonIds(0).isEmpty())
        assertEquals(setOf(12L), draft.withCopies(emptyList()).offeredAddonIds(-1))
        val payload = restored.queue.single().write.game.payload()
        val copies = payload.getJSONArray("copies")
        assertTrue(copies.getJSONObject(0).getBoolean("resolve_unassigned_addons"))
        assertEquals(0, copies.getJSONObject(0).getJSONArray("owned_addon_ids").length())
        assertEquals(13L, copies.getJSONObject(1).getJSONArray("owned_addon_ids").getLong(0))
        assertFalse(payload.has("owned_addon_ids"))
        assertFalse(payload.has("unassigned_addon_ids"))
        val removed = OfflineCollection.decode(queued.enqueue(draft.withCopies(emptyList()), false).encode())
        assertTrue(removed.queue.single().write.game.payload().getBoolean("clear_copy_addons"))
        assertEquals(setOf(12L), removed.visible().single().offeredAddonIds(-1))
    }

    @Test fun migratedCopySelectionsDisplayWithAnUnchangedLegacyRetry() {
        val legacy = game.copy(igdbId = 1942).withCopies(listOf(GameCopy("Steam"), GameCopy("Steam")))
        val saved = collection.copy(games = listOf(legacy)).enqueue(legacy.copy(title = "Neu"), false)
        val sent = saved.queue.single().copy(attempted = true)
        val migrated = legacy.copy(copies = listOf(GameCopy("Steam", ownedAddonIds = setOf(12L)),
            GameCopy("Steam", ownedAddonIds = emptySet())), unassignedAddonIds = emptySet())
        val restored = OfflineCollection.decode(saved.copy(games = listOf(migrated), queue = listOf(sent)).encode())
        assertEquals(migrated.copies, restored.visible().single().ownedCopies)
        assertEquals(sent.write.key, restored.queue.single().write.key)
        assertEquals(sent.write.game.payload().toString(), restored.queue.single().write.game.payload().toString())
        assertFalse(restored.queue.single().write.game.payload().getJSONArray("copies").getJSONObject(0).has("owned_addon_ids"))
    }

    @Test fun offlineChangesSurviveSerializationWithStableKeysAndVersion() {
        val queued = collection.enqueue(game.copy(title = "Geändert"), false)
            .enqueue(Game(title = "Neu", platforms = listOf("PC")), false)
        val restored = OfflineCollection.decode(queued.encode())
        assertEquals(queued, restored)
        assertEquals(listOf("Geändert", "Neu"), restored.visible().map { it.title })
        assertEquals(3, restored.queue.first().write.game.version)
        assertEquals(0, restored.queue.last().write.game.id)
        assertTrue(restored.visible().last().id < 0)
    }

    @Test fun playStationProgressSurvivesRestartWithoutChangingAnOfflineWrite() {
        val original = game.copy(igdbId = 441, platforms = listOf("PlayStation 5"))
        val queued = collection.copy(games = listOf(original)).enqueue(original.copy(title = "Geändert"), false)
        val trophy = PlayStationTrophyProgress("NPWR12345_00", 43,
            mapOf("platinum" to 0, "gold" to 0, "silver" to 3, "bronze" to 21), 59)
        val platform = PlayStationPlatform("PlayStation 5", 120, listOf(trophy))
        val refreshed = queued.copy(games = listOf(original.copy(playStation = listOf(platform))))
        val restored = OfflineCollection.decode(refreshed.encode())
        assertEquals(listOf(platform), restored.visible().single().playStation)
        assertFalse(restored.queue.single().write.game.payload().has("playstation"))
        val reassigned = refreshed.enqueue(original.copy(igdbId = 442), false)
        assertTrue(reassigned.visible().single().playStation.isEmpty())
    }

    @Test fun unsentCreationCanBeEditedAndDeletedWithoutServerOperation() {
        val created = collection.enqueue(Game(title = "Neu"), false)
        val local = created.visible().last()
        val edited = created.enqueue(local.copy(title = "Korrigiert"), false)
        assertEquals(1, edited.queue.size)
        assertEquals("Korrigiert", edited.queue.single().write.game.title)
        assertEquals(0, edited.queue.single().write.game.id)
        val deleted = edited.enqueue(local, true)
        assertTrue(deleted.queue.isEmpty())
        assertEquals(listOf(game), deleted.visible())
    }

    @Test fun deleteHidesTitleAndDiscardRestoresSnapshot() {
        val deleted = collection.enqueue(game, true)
        assertTrue(deleted.visible().isEmpty())
        assertEquals(listOf(game), deleted.copy(queue = emptyList()).visible())
    }

    @Test fun attemptedRequestCannotBeMutatedAfterResponseLoss() {
        val queued = collection.enqueue(game.copy(title = "Geändert"), false)
        val sent = queued.copy(queue = queued.queue.map { it.copy(attempted = true) })
        assertThrows(IllegalStateException::class.java) { sent.enqueue(game.copy(title = "Andere Änderung"), false) }
        assertThrows(IllegalStateException::class.java) { sent.enqueue(game, true) }
        assertEquals(sent, OfflineCollection.decode(sent.encode()))
    }

    @Test fun multipleNewTitlesHaveDistinctLocalIdsAndRejectionsSurviveRestart() {
        val queued = collection.enqueue(Game(title = "A"), false).enqueue(Game(title = "B"), false)
        assertEquals(2, queued.queue.map { it.localId }.distinct().size)
        val rejected = queued.copy(queue = queued.queue.map { it.copy(attempted = true, rejection = "Konflikt") })
        assertEquals(rejected, OfflineCollection.decode(rejected.encode()))
        assertEquals(collection.owner, rejected.owner)
    }
}
