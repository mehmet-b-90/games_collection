package de.gamescollection.viewer

import android.annotation.SuppressLint
import android.app.Application
import android.content.Context
import android.net.Uri
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.viewModelScope
import androidx.core.content.edit
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.delay
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.io.IOException
import java.time.LocalDate
import java.time.ZoneId
import javax.net.ssl.SSLException

internal data class CollectionDetailPage(val previous: Game?, val next: Game?, val position: Int, val total: Int)

data class ViewerState(
    val server: String = "", val username: String? = null, val busy: Boolean = false,
    val serverCertificate: String? = null,
    val local: Boolean = false, val localReady: Boolean = false,
    val administrationOnly: Boolean = false,
    val totpRequired: Boolean = false, val supportsTotp: Boolean = false,
    val privacyEnabled: Boolean = false, val imprintEnabled: Boolean = false,
    val games: List<Game> = emptyList(), val platforms: List<String> = emptyList(),
    val theme: String = "cinematic", val postersPerRow: Int = 2, val showCoverStatus: Boolean = true,
    val titleInsideCover: Boolean = false,
    val error: String? = null, val connected: Boolean = false,
    val igdbStatus: String = "IGDB-Zugang noch nicht eingerichtet. Einmal mit dem Server verbinden.",
    val queue: List<QueuedWrite> = emptyList(),
    val gameDefaults: GameDefaults = GameDefaults(), val supportsGameDefaults: Boolean = false,
    val supportsWishlist: Boolean = false, val steamImportOffered: Boolean? = null,
    val supportsPlayStation: Boolean = false, val supportsPlayStationTrophyRefresh: Boolean = false,
    val playStationImportBlocker: String? = null,
    val avatar: AccountAvatar = AccountAvatar(), val avatarPresets: List<AvatarPreset> = emptyList(),
    val defaultsMessage: String? = null,
    val genreMessage: String? = null,
    val summary: CollectionSummary = CollectionSummary()
) {
    val hasCollection: Boolean get() = localReady || username != null
}

class CollectionViewModel(application: Application, private val savedState: SavedStateHandle) : AndroidViewModel(application) {
    private val preferences = application.getSharedPreferences("viewer", Context.MODE_PRIVATE)
    private val persistence = SessionStore(application)
    private val igdbStore = SessionStore(application, "igdb_access", strict = true)
    private val localIgdbStore = SessionStore(application, "local_igdb_access", strict = true)
    private val igdb = IgdbClient()
    private val localIgdbMutex = Mutex()
    private var confirmedLocalReleases = emptySet<Int>()
    internal var localWishEntries by mutableStateOf<List<WishEntry>>(emptyList())
        private set
    internal var localIgdbRevision by mutableIntStateOf(0)
        private set
    private val offlineStore = OfflineStore(application)
    private var offline: OfflineCollection? = null
    private var api: ApiClient? = null
    internal val coverClient: ApiClient? get() = api?.takeIf {
        sessionVerified && state.connected && !state.administrationOnly
    }
    internal val securityClient: ApiClient? get() = api?.takeIf { sessionVerified && state.connected && state.supportsTotp }

    private var owner: String? = null
    private var sessionVerified = false
    private var friendsJob: Job? = null
    private val friendNotifications = FriendNotifications(application)
    private var friendRequestRevision = 0
    private var supportsFriendRequests by mutableStateOf(false)
    internal val friendNotificationAccount: String?
        get() = owner.takeIf { supportsFriendRequests && coverClient != null }
    internal var incomingFriendCount by mutableIntStateOf(0)
        private set
    var friends by mutableStateOf(FriendsState())
        private set
    internal var steam by mutableStateOf(SteamImportState())
        private set
    internal var playStation by mutableStateOf(PlayStationImportState())
        private set

    private var discoveryJob: Job? = null
    private var discoveryLoadedAt = 0L
    var discovery by mutableStateOf(DiscoveryState())
        private set
    private var filterJob: Job? = null
    private var genreRefreshJob: Job? = null
    var state by mutableStateOf(ViewerState(server = preferences.getString("server", "").orEmpty(),
        local = preferences.getBoolean("local_mode", false),
        serverCertificate = preferences.getString("server_certificate", null),
        theme = preferences.getString("native_theme", "cinematic").orEmpty(),
        showCoverStatus = preferences.getBoolean("show_cover_status", true),
        titleInsideCover = preferences.getBoolean("title_inside_cover", false),
        postersPerRow = preferences.getInt("posters_per_row", 2).coerceIn(1, 3)))
        private set
    var searchResults by mutableStateOf<List<Game>>(emptyList())
        private set
    internal var linkSearchResults by mutableStateOf<List<Game>>(emptyList())
        private set
    var editor by mutableStateOf(EditorState())
        private set
    var filter by mutableStateOf(CollectionFilter())
        private set
    var sort by mutableStateOf(GameSort.NEWEST)
        private set
    var visibleGames by mutableStateOf<List<Game>>(emptyList())
        private set

    init {
        preferences.edit { preferences.all.keys.filter { it.startsWith("recommendation_genres:") }.forEach { remove(it) } }
        state = state.copy(busy = true)
        viewModelScope.launch {
            try {
                if (state.local) {
                    val collection = withContext(Dispatchers.IO) { offlineStore.read(LOCAL_OWNER) }
                        ?: error("Lokale Sammlung fehlt.")
                    publishLocal(collection)
                    state = state.copy(busy = false)
                    return@launch
                }
                val cachedOwner = preferences.getString("offline_owner", null)
                if (cachedOwner != null && cachedOwner.startsWith(state.server + "|")) {
                    offline = withContext(Dispatchers.IO) { offlineStore.read(cachedOwner) }
                    offline?.let { owner = it.owner; state = state.copy(username = it.username, gameDefaults = cachedDefaults(it.owner)); publishOffline() }
                    cachedIgdb()?.let { showIgdbExpiry(it) }
                }
            } catch (error: CancellationException) { throw error }
            catch (_: Exception) {
                state = state.copy(busy = false, error = "Der lokale Sammlungsspeicher konnte nicht gelesen werden. Er wurde nicht überschrieben.")
                return@launch
            }
            state = state.copy(busy = false)
            if (state.server.isNotEmpty()) connect()
        }
    }

    private fun action(clearError: Boolean = true, block: suspend () -> Unit) {
        if (state.busy) return
        state = state.copy(busy = true, error = if (clearError) null else state.error)
        viewModelScope.launch {
            try { block() }
            catch (error: CancellationException) { throw error }
            catch (error: Exception) {
                if (error is IOException && error !is ApiException) state = state.copy(connected = false)
                val message = when (error) {
                    is SSLException -> ServerCertificate.connectionError(error, state.serverCertificate != null)
                    is ApiException -> error.message.orEmpty()
                    is IOException -> when {
                        state.local -> "Der Vorgang konnte nicht abgeschlossen werden. Prüfe den Dateizugriff und versuche es erneut."
                        state.administrationOnly -> "Der Server ist derzeit nicht erreichbar."
                        else -> "Server nicht erreichbar. Lokal gespeicherte Änderungen bleiben erhalten. Synchronisiere später erneut."
                    }
                    is IllegalStateException -> error.message.orEmpty()
                    else -> "Die Serverantwort konnte nicht verarbeitet werden. Prüfe, ob Server und App aktuell sind."
                }
                if (error is ApiException && error.status == 401 && !state.local && state.username != null) {
                    withContext(Dispatchers.IO) { api?.clearSession() }
                    resetAccount(preserveDraft = true)
                    state = state.copy(username = null, games = emptyList(), summary = CollectionSummary(),
                        error = "Deine Sitzung ist abgelaufen. Bitte melde dich erneut an.")
                } else {
                    state = state.copy(error = if (editor.pending != null)
                        "$message Der Ausgang der Änderung ist unklar. Nutze im Spieldialog ‚Vorgang erneut prüfen‘." else message)
                }
            } finally { state = state.copy(busy = false) }
        }
    }

    @SuppressLint("UseKtx") // Check the disk commit before opening the local collection.
    internal fun startLocal(clientId: String? = null, token: String? = null) = action {
        check(state.server.isEmpty() && !state.local)
        if (clientId != null && token != null) configureLocalIgdb(clientId, token)
        val collection = withContext(Dispatchers.IO) {
            val value = offlineStore.read(LOCAL_OWNER) ?: newLocalCollection().also(offlineStore::write)
            check(preferences.edit().putBoolean("local_mode", true).commit()) {
                "Der eigenständige Modus konnte nicht gespeichert werden."
            }
            value
        }
        publishLocal(collection)
    }

    private suspend fun publishLocal(collection: OfflineCollection) {
        owner = LOCAL_OWNER
        offline = collection
        editor = EditorState.restoreForOwner(savedState["editor"], savedState["editor_owner"], LOCAL_OWNER)
        state = state.copy(local = true, gameDefaults = cachedDefaults(LOCAL_OWNER), supportsGameDefaults = true,
            supportsWishlist = true, igdbStatus = LOCAL_TOKEN_MISSING)
        cachedIgdb()?.let(::showIgdbExpiry)
        publishOffline()
        state = state.copy(localReady = true)
    }

    internal fun saveLocalIgdb(clientId: String, token: String, saved: () -> Unit) = action {
        check(state.localReady)
        configureLocalIgdb(clientId, token)
        showIgdbExpiry(checkNotNull(cachedIgdb()))
        localIgdbRevision++
        saved()
    }

    private suspend fun configureLocalIgdb(clientId: String, token: String) {
        try {
            withContext(Dispatchers.IO) {
                val credentials = igdb.validateLocal(clientId.trim(), token.trim())
                localIgdbMutex.withLock { localIgdbStore.write(listOf(credentials.encode())) }
            }
        } catch (error: CancellationException) { throw error }
        catch (error: IgdbException) {
            error(if (error.expired) LOCAL_TOKEN_EXPIRED else error.message.orEmpty())
        } catch (_: IOException) {
            error("IGDB oder Twitch ist derzeit nicht erreichbar. Prüfe deine Internetverbindung.")
        } catch (_: org.json.JSONException) {
            error("Der IGDB-Zugang konnte nicht geprüft werden. Prüfe die Client-ID und das App Access Token.")
        } catch (_: IllegalArgumentException) {
            error("Dieses App Access Token ist ungültig oder läuft in Kürze ab.")
        }
    }

    internal fun exportLocal(uri: Uri, exported: () -> Unit) = action {
        val collection = checkNotNull(offline?.takeIf { it.owner == LOCAL_OWNER })
        try {
            withContext(Dispatchers.IO) {
                val content = LocalBackup.encode(collection)
                val resolver = getApplication<Application>().contentResolver
                checkNotNull(resolver.openOutputStream(uri, "wt")).use { it.write(content) }
            }
        } catch (error: CancellationException) { throw error }
        catch (error: IllegalStateException) {
            error(error.message?.takeIf { it == "Die Sicherung überschreitet 32 MiB." }
                ?: "Die Sicherungsdatei konnte nicht geschrieben werden.")
        } catch (_: Exception) { error("Die Sicherungsdatei konnte nicht geschrieben werden.") }
        exported()
    }

    internal fun restoreLocal(uri: Uri, restored: () -> Unit) = action {
        check(state.localReady)
        val collection = try {
            withContext(Dispatchers.IO) {
                val resolver = getApplication<Application>().contentResolver
                checkNotNull(resolver.openInputStream(uri)).use(LocalBackup::read)
            }
        } catch (error: CancellationException) { throw error }
        catch (_: Exception) {
            error("Die Datei konnte nicht gelesen werden. Wähle eine gültige Games-Collection-Sicherung bis 32 MiB.")
        }
        confirmedLocalReleases = emptySet()
        persist(collection)
        searchResults = emptyList()
        clearLinkSearch()
        filter = CollectionFilter()
        calculateVisible()
        updateEditor(EditorState())
        restored()
    }

    private fun localToday() = LocalDate.now(ZoneId.of("Europe/Berlin"))

    private fun publishLocalWishes() {
        val today = localToday()
        localWishEntries = offline?.localWishes.orEmpty().map { wish ->
            wish.entry(wish.game.igdbId in confirmedLocalReleases, today)
        }
    }

    internal fun chooseLocalWish(game: Game, chosen: (List<WishRelease>) -> Unit) = action {
        check(state.localReady)
        val id = checkNotNull(game.igdbId)
        val options = localMetadata { igdb.releases(it, listOf(id))[id].orEmpty() }.getOrNull().orEmpty()
        chosen(options + WishRelease.OPEN)
    }

    internal fun saveLocalWish(game: Game, release: WishRelease, saved: () -> Unit) = action {
        val collection = checkNotNull(offline?.takeIf { it.owner == LOCAL_OWNER })
        if (collection.localWishes.none { it.game.igdbId == game.igdbId }) {
            val id = checkNotNull(game.igdbId)
            val today = localToday()
            if (release.day != null) confirmedLocalReleases += id
            persist(collection.copy(localWishes = collection.localWishes +
                LocalWish(game, release, today, seen = release.day?.let { it <= today } == true)))
        }
        saved()
    }

    internal fun removeLocalWish(game: Game) = action {
        val collection = checkNotNull(offline?.takeIf { it.owner == LOCAL_OWNER })
        persist(collection.copy(localWishes = collection.localWishes.filterNot { it.game.igdbId == game.igdbId }))
    }

    internal fun markLocalWishesSeen(items: List<WishEntry>) = action {
        val collection = checkNotNull(offline?.takeIf { it.owner == LOCAL_OWNER })
        val ids = items.map { it.game.igdbId }.toSet()
        persist(collection.copy(localWishes = collection.localWishes.map {
            if (it.game.igdbId in ids) it.copy(seen = true) else it
        }))
    }

    internal fun refreshLocalWishes() {
        val collection = offline?.takeIf { it.owner == LOCAL_OWNER } ?: return
        val ids = collection.localWishes.filter { it.release.platform > 0 || it.release.region.isNotEmpty() }
            .mapNotNull { it.game.igdbId }
        if (ids.isEmpty()) return
        action {
            val options = localMetadata { igdb.releases(it, ids) }.getOrNull().orEmpty()
            confirmedLocalReleases = options.keys
            val updated = collection.localWishes.map { wish ->
                val candidates = options[wish.game.igdbId] ?: return@map wish
                val release = candidates.find { it.platform == wish.release.platform && it.region == wish.release.region }
                    ?: wish.release.copy(day = null, description = wish.release.description.substringBeforeLast(" · ") + " · Termin offen")
                wish.copy(release = release)
            }
            if (updated != collection.localWishes) persist(collection.copy(localWishes = updated))
            else publishLocalWishes()
        }
    }

    private suspend fun <T> localMetadata(load: suspend (IgdbCredentials) -> T): Result<T> {
        val credentials = cachedIgdb()
        if (credentials == null || !credentials.valid()) {
            if (credentials != null) showIgdbExpiry(credentials)
            return Result.failure(IgdbException(state.igdbStatus))
        }
        return try { Result.success(withContext(Dispatchers.IO) { load(credentials) }) }
        catch (error: CancellationException) { throw error }
        catch (error: IgdbException) {
            if (error.expired) invalidateLocalIgdb(credentials)
            Result.failure(if (error.expired) IgdbException(LOCAL_TOKEN_EXPIRED, true) else error)
        } catch (error: Exception) { Result.failure(error) }
    }

    private suspend fun invalidateLocalIgdb(credentials: IgdbCredentials) {
        localIgdbMutex.withLock {
            if (cachedIgdb()?.token == credentials.token) {
                withContext(Dispatchers.IO) { localIgdbStore.write(emptyList()) }
                state = state.copy(igdbStatus = LOCAL_TOKEN_EXPIRED)
            }
        }
    }

    internal suspend fun localDurations(id: Int) = localMetadata { igdb.durations(it, id) }
    internal suspend fun localAddons(id: Int) = localMetadata { igdb.addons(it, id) }

    internal fun cacheLocalMetadata(id: Int, igdbId: Int, durations: IgdbDurations? = null,
        addons: List<GameAddon>? = null) {
        val value = offline?.takeIf { it.owner == LOCAL_OWNER } ?: return
        val game = value.games.firstOrNull { it.id == id && it.igdbId == igdbId } ?: return
        val updated = game.copy(igdbPlaytime = durations ?: game.igdbPlaytime,
            igdbAddons = addons?.let { addonOptions(it, game.igdbAddons, game.addonIdsForCatalog) } ?: game.igdbAddons)
        if (updated != game) action { persist(value.copy(games = value.games.map { if (it.id == id) updated else it })) }
    }

    fun connect(
        address: String = state.server,
        allowHttp: Boolean = address.startsWith("http://"),
        certificate: String? = state.serverCertificate.takeIf { address == state.server }
    ) {
        if (state.local) return
        val normalized = try { ServerAddress.normalize(address, allowHttp) }
        catch (error: IllegalArgumentException) { state = state.copy(error = error.message); return }
        if (certificate != null && !normalized.startsWith("https://")) {
            state = state.copy(error = "Eigene Zertifikate benötigen eine HTTPS-Adresse.")
            return
        }
        action {
            val changed = normalized != state.server
            if (changed || certificate != state.serverCertificate || api == null) {
                genreRefreshJob?.cancel()
                if (changed) {
                    resetAccount()
                    state = ViewerState(server = normalized, busy = true, theme = state.theme,
                        postersPerRow = state.postersPerRow, showCoverStatus = state.showCoverStatus,
                        titleInsideCover = state.titleInsideCover)
                }
                val previous = api
                state = state.copy(connected = false, genreMessage = null, totpRequired = false)
                api = null
                api = withContext(Dispatchers.IO) {
                    if (changed) { previous?.clearSession(); persistence.write(emptyList()) }
                    ApiClient.create(normalized, persistence, certificate, previous)
                }
                preferences.edit {
                    putString("server", normalized)
                    putString("server_certificate", certificate)
                }
                state = state.copy(serverCertificate = certificate)
            }
            val session = withContext(Dispatchers.IO) { api!!.session() }
            applySession(session)
            if (state.username != null && !state.administrationOnly) synchronize()
        }
    }

    private suspend fun applySession(session: JSONObject) {
        val user = session.optJSONObject("user")
        val capabilities = session.optJSONObject("capabilities")
        val administrationOnly = capabilities?.optBoolean("admin_control_panel") == true && user?.optBoolean("is_admin") == true
        val nextOwner = user?.let { "${state.server}|${it.getInt("id")}" }
        if (owner != nextOwner || state.administrationOnly != administrationOnly) {
            steam = SteamImportState()
            playStation = PlayStationImportState()
            resetFriendNotifications()
            closeFriends()
            resetDiscovery()
            genreRefreshJob?.cancel()
            val nextOffline = if (nextOwner == null || administrationOnly) null
                else withContext(Dispatchers.IO) { offlineStore.read(nextOwner) }
            searchResults = emptyList(); clearLinkSearch()
            filterJob?.cancel(); filter = CollectionFilter(); sort = GameSort.NEWEST; visibleGames = emptyList()
            editor = if (administrationOnly) EditorState()
                else EditorState.restoreForOwner(savedState["editor"], savedState["editor_owner"], nextOwner)
            if (owner != null) withContext(Dispatchers.IO) { igdbStore.write(emptyList()) }
            owner = nextOwner
            offline = nextOffline
            state = state.copy(games = emptyList(), queue = emptyList(), summary = CollectionSummary(), genreMessage = null)
            // Keep a restored draft while anonymous; release it only after a verified account change or logout.
            if (nextOwner != null && !administrationOnly) updateEditor(editor)
        }
        if (!sessionVerified && nextOwner != null && !administrationOnly) {
            editor = EditorState.restoreForOwner(savedState["editor"], savedState["editor_owner"], nextOwner)
        }
        sessionVerified = nextOwner != null
        supportsFriendRequests = !administrationOnly && capabilities?.optBoolean("friendships") == true
        val defaults = GameDefaults.fromJson(user?.optJSONObject("game_defaults"))
        state = state.copy(connected = true, username = user?.text("username"), gameDefaults = defaults,
            totpRequired = false, supportsTotp = capabilities?.optBoolean("totp") == true,
            administrationOnly = administrationOnly, privacyEnabled = session.optBoolean("privacy_enabled"),
            imprintEnabled = session.optBoolean("imprint_enabled"),
            supportsWishlist = !administrationOnly && capabilities?.optBoolean("wishlist") == true,
            steamImportOffered = capabilities?.takeIf { !administrationOnly && it.has("steam_import") }
                ?.optBoolean("steam_import"),
            supportsPlayStation = !administrationOnly && capabilities?.optBoolean("playstation_import") == true,
            supportsPlayStationTrophyRefresh = !administrationOnly && capabilities?.optBoolean("playstation_trophy_refresh") == true,
            playStationImportBlocker = session.text("playstation_import_blocker").takeIf { it.isNotEmpty() },
            supportsGameDefaults = !administrationOnly && capabilities?.optBoolean("game_defaults") == true,
            avatar = AccountAvatar.fromJson(user), avatarPresets = AvatarPreset.fromSession(session),
            defaultsMessage = null)
        if (nextOwner != null && !administrationOnly) {
            preferences.edit { putString("game_defaults:$nextOwner", defaults.json().toString()) }
            if (offline == null) offline = OfflineCollection(nextOwner, user!!.text("username"))
            preferences.edit { putString("offline_owner", nextOwner) }
            publishOffline()
        } else preferences.edit { remove("offline_owner") }
    }

    private suspend fun resetAccount(preserveDraft: Boolean = false) {
        steam = SteamImportState()
        playStation = PlayStationImportState()
        resetFriendNotifications()
        closeFriends()
        resetDiscovery()
        genreRefreshJob?.cancel()
        withContext(Dispatchers.IO) { igdbStore.write(emptyList()) }
        state = state.copy(igdbStatus = "IGDB-Zugang noch nicht eingerichtet.")
        offline = null
        sessionVerified = false
        preferences.edit { remove("offline_owner") }
        state = state.copy(queue = emptyList(), gameDefaults = GameDefaults(), supportsGameDefaults = false,
            administrationOnly = false,
            steamImportOffered = null, supportsPlayStation = false, supportsPlayStationTrophyRefresh = false,
            playStationImportBlocker = null,
            avatar = AccountAvatar(), avatarPresets = emptyList(),
            defaultsMessage = null, genreMessage = null)
        filterJob?.cancel(); owner = null; editor = EditorState(); searchResults = emptyList(); clearLinkSearch()
        filter = CollectionFilter(); sort = GameSort.NEWEST; visibleGames = emptyList()
        if (!preserveDraft) { savedState.remove<String>("editor"); savedState.remove<String>("editor_owner") }
    }

    private suspend fun persist(value: OfflineCollection) {
        try { withContext(Dispatchers.IO) { offlineStore.write(value) } }
        catch (error: CancellationException) { throw error }
        catch (error: Exception) { throw IllegalStateException("Die Änderung konnte nicht lokal gespeichert werden. Prüfe den freien Gerätespeicher und versuche es erneut.", error) }
        offline = value
        publishOffline()
    }

    private suspend fun publishOffline() {
        val value = offline ?: return
        val games = withContext(Dispatchers.Default) { value.visible() }
        val summary = withContext(Dispatchers.Default) { CollectionSummary.from(games) }
        state = state.copy(games = games, platforms = value.platforms, queue = value.queue, summary = summary)
        if (state.local) publishLocalWishes()
        calculateVisible()
    }

    private suspend fun loadCollection(completedKey: String? = null, checkGenres: Boolean = true) {
        val result = withContext(Dispatchers.IO) { api!!.collection() }
        val games = withContext(Dispatchers.Default) { result.getJSONArray("games").objects().map(Game::fromJson) }
        val value = offline ?: return
        persist(value.copy(games = games, platforms = result.getJSONArray("platforms").strings(),
            queue = value.queue.filterNot { it.write.key == completedKey }))
        val details = editor.game?.takeUnless { editor.editing || editor.pending != null }
        if (details != null) {
            val current = state.games.firstOrNull { it.id == details.id }
            // A synced local creation now has a server ID. Close details for the
            // obsolete negative ID so another edit cannot send a second create.
            if (current == null) updateEditor(EditorState())
            else if (current != details) updateEditor(editor.copy(game = current))
        }
        state = state.copy(connected = true)
        if (completedKey == null && checkGenres) {
            val work = result.optJSONObject("genre_work")
            val backfill = BuildConfig.VERSION_NAME == "0.60" && work?.optBoolean("backfill") == true
            if (backfill || work?.optBoolean("pending") == true) refreshGenres(backfill)
            else state = state.copy(genreMessage = null)
        }
    }

    private fun refreshGenres(backfill: Boolean) {
        val client = coverClient ?: return
        val account = owner ?: return
        if (genreRefreshJob?.isActive == true) return
        state = state.copy(genreMessage = "Genres und Themen werden ergänzt …")
        genreRefreshJob = viewModelScope.launch {
            var result: String
            var waits = 0
            try {
                do {
                    result = withContext(Dispatchers.IO) { client.refreshCollectionGenres(backfill) }
                    if (owner != account || coverClient !== client) return@launch
                    if (result == "running") {
                        delay(2000)
                        waits += 1
                    } else {
                        waits = 0
                        if (result == "more") delay(300)
                    }
                } while (result == "more" || (result == "running" && waits < 32))
            } catch (error: CancellationException) {
                throw error
            } catch (_: Exception) {
                result = "unavailable"
            }
            // Serialize snapshot persistence with normal collection actions.
            while (state.busy && owner == account && coverClient === client) delay(100)
            if (owner != account || coverClient !== client) return@launch
            action(clearError = false) {
                state = state.copy(genreMessage = "Genres und Themen werden bei der nächsten Synchronisierung weiter ergänzt.")
                try {
                    loadCollection(checkGenres = false)
                    if (result == "complete") state = state.copy(genreMessage = null)
                } catch (error: CancellationException) {
                    throw error
                } catch (_: Exception) {
                    // This optional metadata refresh can resume on the next synchronization.
                }
            }
        }
    }

    private suspend fun synchronize() {
        // Always verify the server account before sending any account-bound outbox entry.
        val expectedOwner = owner
        applySession(withContext(Dispatchers.IO) { api!!.session() })
        if (state.administrationOnly || owner == null || (expectedOwner != null && owner != expectedOwner)) return
        val keys = offline?.queue.orEmpty().map { it.write.key }
        for (key in keys) {
            val value = offline ?: return
            val entry = value.queue.first { it.write.key == key }
            if (entry.rejection != null) continue
            if (!entry.write.deleting) api!!.requireGameWriteSupport(entry.write.game)
            if (!entry.write.deleting && entry.write.game.customCoverEdit != null) requireCoverSupport()
            persist(value.copy(queue = value.queue.map { if (it.write.key == key) it.copy(attempted = true) else it }))
            try {
                val write = entry.write
                if (write.deleting) api!!.delete(write.game, key) else api!!.save(write.game, key)
            } catch (error: ApiException) {
                if (error.status in listOf(400, 403, 404, 409, 422)) {
                    val current = offline!!
                    persist(current.copy(queue = current.queue.map {
                        if (it.write.key == key) it.copy(rejection = error.message) else it
                    }))
                    continue
                } else throw error
            }
            // A failed reload must never classify an already accepted write as rejected.
            loadCollection(completedKey = key)
        }
        loadCollection()
        prepareIgdb()
        if (state.queue.any { it.rejection != null }) state = state.copy(error =
            "Einige Änderungen wurden abgelehnt. Öffne die ausstehenden Änderungen, um die Meldung zu prüfen. Der lokale Stand bleibt erhalten.")
    }

    fun discardQueued(key: String) = action {
        val value = offline ?: return@action
        val entry = value.queue.firstOrNull { it.write.key == key } ?: return@action
        check(!entry.attempted || entry.rejection != null) { "Der Ausgang ist unklar. Bitte zuerst synchronisieren." }
        persist(value.copy(queue = value.queue.filterNot { it.write.key == key }))
    }

    fun changeFilter(value: CollectionFilter) {
        val debounce = value.query != filter.query
        filter = value
        calculateVisible(debounce)
    }
    fun changeSort(value: GameSort) { sort = value; calculateVisible() }
    private fun calculateVisible(debounce: Boolean = false) {
        filterJob?.cancel()
        val games = state.games
        val selectedFilter = filter
        val selectedSort = sort
        filterJob = viewModelScope.launch {
            if (debounce) delay(120)
            visibleGames = withContext(Dispatchers.Default) {
                val context = currentCoroutineContext()
                games.filtered(selectedFilter, selectedSort) { context.ensureActive() }
            }
        }
    }

    private fun updateEditor(value: EditorState) {
        editor = value
        owner?.let { savedState["editor_owner"] = it; savedState["editor"] = value.encode() }
    }
    fun showSearch() {
        if (editor.pending != null) { updateEditor(editor.copy(open = true)); return }
        clearSearch(); updateEditor(EditorState(adding = true, open = true))
    }
    fun showGame(game: Game, editing: Boolean = false) {
        if (editor.pending != null) { updateEditor(editor.copy(open = true)); return }
        val queued = offline?.queue?.find { it.localId == game.id }
        if (queued?.attempted == true) {
            state = state.copy(error = queued.rejection ?: "Für diesen Titel ist eine Übertragung offen. Bitte zuerst synchronisieren; Details stehen unter den ausstehenden Änderungen.")
            return
        }
        updateEditor(EditorState(game = game, editing = editing, open = true))
    }
    internal fun collectionDetailPage(gameId: Int): CollectionDetailPage? {
        val current = visibleGames.indexOfFirst { it.id == gameId }
        if (current < 0) return null
        val blocked = state.queue.filter { it.attempted }.map { it.localId }.toSet()
        val previous = (current - 1 downTo 0).firstOrNull { visibleGames[it].id !in blocked }
        val next = (current + 1..visibleGames.lastIndex).firstOrNull { visibleGames[it].id !in blocked }
        return CollectionDetailPage(previous?.let(visibleGames::get), next?.let(visibleGames::get),
            current + 1, visibleGames.size)
    }

    fun browseCollection(gameId: Int) {
        if (state.busy || !editor.open || editor.editing || editor.adding || editor.pending != null) return
        val (previous, next) = collectionDetailPage(editor.game?.id ?: return) ?: return
        listOfNotNull(previous, next).firstOrNull { it.id == gameId }?.let { showGame(it) }
    }
    fun startEditing() { updateEditor(editor.copy(editing = true)) }
    fun selectSearchResult(game: Game) {
        if (!state.busy && editor.adding && editor.pending == null) {
            updateEditor(editor.copy(game = state.gameDefaults.applyTo(game, state.platforms), editing = true))
        }
    }
    fun changeDraft(game: Game) { if (!state.busy && editor.pending == null) updateEditor(editor.copy(game = game)) }
    internal fun linkDraftToIgdb(match: Game): Boolean {
        if (state.busy || editor.pending != null || !editor.open || !editor.editing) return false
        val draft = editor.game ?: return false
        val linked = draft.withIgdbLink(match)
        if (linked == draft) return false
        if (state.games.any { it.id != draft.id && it.igdbId == linked.igdbId }) {
            state = state.copy(error = "Dieser IGDB-Titel ist bereits in deiner Sammlung.")
            return false
        }
        changeDraft(linked)
        clearLinkSearch()
        return true
    }
    internal fun cacheGameAddons(id: Int, igdbId: Int, client: ApiClient, options: List<GameAddon>) {
        val value = offline ?: return
        if (coverClient !== client || state.busy) return
        val game = value.games.firstOrNull { it.id == id && it.igdbId == igdbId } ?: return
        val catalog = addonOptions(options, game.igdbAddons, game.addonIdsForCatalog)
        if (game.igdbAddons == catalog) return
        action {
            persist(value.copy(games = value.games.map {
                if (it.id == id) it.copy(igdbAddons = catalog) else it
            }))
        }
    }

    fun pickCover(uri: Uri) = action {
        val draft = editor.game?.takeIf { editor.open && editor.editing && editor.pending == null } ?: return@action
        val image = try {
            withContext(Dispatchers.IO) { prepareJpeg(getApplication(), uri) }
        } catch (error: CancellationException) {
            throw error
        } catch (_: Exception) {
            error("Dieses Bild konnte nicht als Cover geladen werden. Wähle bitte ein anderes Bild.")
        }
        updateEditor(editor.copy(game = draft.copy(customCoverEdit = image)))
    }

    private fun requireCoverSupport() {
        check(api?.supportsCustomCovers == true) { "Bitte aktualisiere den Games-Collection-Server, damit eigene Cover gespeichert werden können." }
    }

    internal fun saveProfileAvatar(change: AvatarChange, saved: () -> Unit) = action {
        val client = checkNotNull(coverClient?.takeIf { state.avatarPresets.isNotEmpty() }) {
            "Zum Speichern des Profilbilds bitte mit einem aktuellen Server verbinden."
        }
        val avatar = withContext(Dispatchers.IO) { client.saveProfileAvatar(change) }
        state = state.copy(avatar = avatar)
        saved()
    }

    fun dismissEditor() {
        if (!state.busy) updateEditor(when {
            editor.pending != null -> editor.copy(open = false)
            editor.adding && editor.game != null -> editor.copy(game = null, editing = false)
            else -> EditorState()
        })
    }

    fun login(username: String, password: String, remember: Boolean) = action {
        try {
            applySession(withContext(Dispatchers.IO) { api!!.login(username.trim(), password, remember) })
        } catch (_: TotpRequired) {
            state = state.copy(totpRequired = true)
            return@action
        }
        if (!state.administrationOnly) synchronize()
    }
    internal fun loginTotp(code: String) = action {
        try {
            applySession(withContext(Dispatchers.IO) { api!!.loginTotp(code.trim()) })
        } catch (error: ApiException) {
            if (error.status == 410) state = state.copy(totpRequired = false)
            throw error
        }
        if (!state.administrationOnly) synchronize()
    }
    internal fun cancelTotpLogin() = action {
        try { withContext(Dispatchers.IO) { api!!.cancelTotpLogin() } }
        finally { state = state.copy(totpRequired = false) }
    }
    fun refresh() = action { synchronize() }

    internal fun refreshServerSettings() {
        val client = api ?: return
        action { applySession(withContext(Dispatchers.IO) { client.session() }) }
    }

    private fun steamAction(importing: Boolean = false, block: suspend (ApiClient) -> Unit) = action {
        steam = steam.copy(error = null)
        try {
            block(checkNotNull(coverClient) { "Verbinde dich mit dem Server, um Steam zu nutzen." })
        } catch (error: CancellationException) {
            throw error
        } catch (error: ApiException) {
            if (error.status == 401) throw error
            steam = steam.copy(error = error.message, reloadRequired = importing && error.status == 409,
                retryOnly = importing && error.status >= 500)
        } catch (_: IOException) {
            steam = steam.copy(error = if (importing) "Der Import konnte nicht bestätigt werden. Wiederhole ihn mit derselben Auswahl."
                else "Der Server ist gerade nicht erreichbar.", retryOnly = importing)
        } catch (error: IllegalStateException) {
            steam = steam.copy(error = error.message)
        }
    }

    internal fun loadSteam() {
        if (steam.preview == null) steamAction { steam = steam.copy(status = it.steamStatus()) }
    }

    internal fun connectSteam(open: (String) -> Unit) = steamAction {
        val status = it.steamStatus()
        steam = steam.copy(status = status)
        if (status.name == null) open(checkNotNull(status.browserUrl) { "Die Steam-Anmeldung ist auf diesem Server nicht verfügbar." })
    }

    internal fun unlinkSteam() = steamAction {
        it.unlinkSteam()
        steam = SteamImportState(status = it.steamStatus(), message = "Steam-Verbindung getrennt.")
    }

    internal fun loadSteamPreview() = steamAction {
        if (state.queue.isNotEmpty()) synchronize()
        check(state.queue.isEmpty()) { "Synchronisiere zuerst die ausstehenden Änderungen deiner Sammlung." }
        val preview = it.steamPreview()
        steam = steam.copy(preview = preview, selected = emptySet(), reloadRequired = false, retryOnly = false, message = null)
    }

    internal fun selectSteam(appId: Long, checked: Boolean) {
        if (!state.busy && !steam.retryOnly && !steam.reloadRequired) {
            steam = steam.copy(selected = if (checked) steam.selected + appId else steam.selected - appId)
        }
    }

    internal fun selectAllSteam(checked: Boolean) {
        if (!state.busy && !steam.retryOnly && !steam.reloadRequired) {
            steam = steam.copy(selected = if (checked) steam.preview?.eligible.orEmpty() else emptySet())
        }
    }

    internal fun cancelSteamPreview() {
        if (state.busy) return
        val refreshAfterUnknownResult = steam.retryOnly
        steam = SteamImportState(status = steam.status)
        if (refreshAfterUnknownResult) refresh()
    }

    internal fun finishSteamImport() = steamAction(importing = true) {
        val preview = steam.preview ?: return@steamAction
        if (steam.selected.isEmpty() || steam.reloadRequired) return@steamAction
        check(state.queue.isEmpty()) { "Synchronisiere zuerst die ausstehenden Änderungen deiner Sammlung." }
        val count = it.importSteam(preview, steam.selected)
        val message = if (count == 1) "1 Spiel importiert." else "$count Spiele importiert."
        steam = SteamImportState(status = steam.status, message = message)
        try {
            loadCollection()
        } catch (error: CancellationException) {
            throw error
        } catch (_: Exception) {
            steam = steam.copy(error = "Der Import war erfolgreich. Synchronisiere die Sammlung erneut, um die Titel zu sehen.")
        }
    }

    private fun playStationAction(importing: Boolean = false, block: suspend (ApiClient) -> Unit) = action {
        playStation = playStation.copy(error = null)
        try {
            block(checkNotNull(coverClient) { "Verbinde dich mit dem Server, um PlayStation zu nutzen." })
        } catch (error: CancellationException) {
            throw error
        } catch (error: ApiException) {
            if (error.status == 401) throw error
            playStation = if (importing && error.status == 409) PlayStationImportState(error = error.message)
                else playStation.copy(error = error.message, retryOnly = importing && error.status >= 500)
        } catch (_: IOException) {
            playStation = playStation.copy(error = if (importing) "Der Import konnte nicht bestätigt werden. Wiederhole ihn mit derselben Auswahl."
                else "Der Server ist gerade nicht erreichbar.", retryOnly = importing)
        } catch (error: IllegalStateException) {
            playStation = playStation.copy(error = error.message)
        }
    }

    internal fun loadPlayStationPreview(code: String) = playStationAction {
        if (state.queue.isNotEmpty()) synchronize()
        check(state.queue.isEmpty()) { "Synchronisiere zuerst die ausstehenden Änderungen deiner Sammlung." }
        playStation = PlayStationImportState(preview = it.playStationPreview(code))
    }

    internal fun refreshPlayStationTrophies(code: String? = null) = playStationAction {
        playStation = PlayStationImportState(refreshingTrophies = true, trophyCodeRequired = code != null)
        val result = try {
            it.refreshPlayStationTrophies(code)
        } catch (error: ApiException) {
            if (error.status != 428) throw error
            playStation = playStation.copy(trophyCodeRequired = true, message = error.message)
            return@playStationAction
        }
        playStation = PlayStationImportState(refreshingTrophies = true, message = result.message)
        if (result.matched > 0) {
            try {
                loadCollection()
            } catch (error: CancellationException) {
                throw error
            } catch (_: Exception) {
                playStation = playStation.copy(error = "Der Trophäenstand wurde auf dem Server aktualisiert. Lade die Sammlung erneut.")
            }
        }
    }

    internal fun selectPlayStation(id: Int, checked: Boolean) {
        if (!state.busy && !playStation.retryOnly) {
            playStation = playStation.copy(selected = if (checked) playStation.selected + id else playStation.selected - id)
        }
    }

    internal fun selectAllPlayStation(checked: Boolean) {
        if (!state.busy && !playStation.retryOnly) {
            playStation = playStation.copy(selected = if (checked) playStation.preview?.eligible.orEmpty() else emptySet())
        }
    }

    internal fun replacePlayStationTime(id: Int, replace: Boolean) {
        if (!state.busy && !playStation.retryOnly) {
            playStation = playStation.copy(replace = if (replace) playStation.replace + id else playStation.replace - id)
        }
    }

    internal fun cancelPlayStationPreview() {
        if (state.busy) return
        val refreshAfterUnknownResult = playStation.retryOnly
        playStation = PlayStationImportState()
        if (refreshAfterUnknownResult) refresh()
    }

    internal fun finishPlayStationImport() = playStationAction(importing = true) {
        val preview = playStation.preview ?: return@playStationAction
        if (playStation.selected.isEmpty()) return@playStationAction
        check(state.queue.isEmpty()) { "Synchronisiere zuerst die ausstehenden Änderungen deiner Sammlung." }
        val count = it.importPlayStation(preview, playStation.selected, playStation.replacements)
        playStation = PlayStationImportState(message = if (count == 1) "1 Spiel übernommen." else "$count Spiele übernommen.")
        try {
            loadCollection()
        } catch (error: CancellationException) {
            throw error
        } catch (_: Exception) {
            playStation = playStation.copy(error = "Der Import war erfolgreich. Synchronisiere die Sammlung erneut, um die Titel zu sehen.")
        }
    }
    fun logout() = action {
        try { withContext(Dispatchers.IO) { api?.logout() } }
        finally { resetAccount(); state = state.copy(username = null, games = emptyList(), summary = CollectionSummary()) }
    }
    fun changeStatus(gameId: Int, status: String) = action {
        check(editor.pending == null) { "Bitte kläre zuerst den offenen Vorgang im Spieldialog." }
        val value = offline ?: error("Bitte lade deine Sammlung zunächst einmal online.")
        val next = if (state.local) {
            check(status in GAME_STATUSES)
            val game = value.games.firstOrNull { it.id == gameId } ?: error("Dieser Titel ist nicht mehr in deiner Sammlung.")
            value.writeLocally(game.copy(status = status), deleting = false)
        } else value.changeStatus(gameId, status)
        if (next == value) return@action
        persist(next)
        if (state.connected) synchronize()
    }
    fun save(game: Game) { write(PendingGameWrite(game.withCopies(game.ownedCopies))) }
    fun saveCopies(game: Game, saved: () -> Unit) = action {
        val value = offline ?: error("Bitte lade deine Sammlung zunächst einmal online.")
        val updated = game.withCopies(game.ownedCopies)
        if (state.connected) api!!.requireGameWriteSupport(updated)
        val next = if (state.local) value.writeLocally(updated, deleting = false) else value.enqueue(updated, deleting = false)
        persist(next)
        updateEditor(editor.copy(game = if (state.local) next.games.first { it.id == updated.id } else updated, editing = false))
        saved()
        if (state.connected) synchronize()
    }
    fun delete(game: Game) { write(PendingGameWrite(game, deleting = true)) }
    fun retryWrite() { editor.pending?.let(::write) }
    private fun write(proposed: PendingGameWrite) = action {
        val value = offline ?: error("Bitte lade deine Sammlung zunächst einmal online.")
        if (state.local) {
            persist(value.writeLocally(proposed.game, deleting = proposed.deleting))
            updateEditor(EditorState())
            return@action
        }
        val legacy = editor.pending
        if (legacy == null && !proposed.deleting && state.connected) api!!.requireGameWriteSupport(proposed.game)
        if (!proposed.deleting && proposed.game.customCoverEdit != null && state.connected) requireCoverSupport()
        val next = if (legacy != null) {
            val id = if (legacy.game.id == 0) value.nextId else legacy.game.id
            value.copy(queue = value.queue + QueuedWrite(legacy, id, attempted = true),
                nextId = if (legacy.game.id == 0) value.nextId - 1 else value.nextId)
        } else value.enqueue(proposed.game, proposed.deleting)
        persist(next)
        updateEditor(EditorState())
        if (state.connected) synchronize()
    }

    private suspend fun cachedIgdb(): IgdbCredentials? {
        val account = owner ?: return null
        val store = if (account == LOCAL_OWNER) localIgdbStore else igdbStore
        return withContext(Dispatchers.IO) { IgdbCredentials.restore(store.read().firstOrNull(), account) }
    }

    private fun showIgdbExpiry(value: IgdbCredentials) {
        val date = java.time.Instant.ofEpochMilli(value.expiresAt).atZone(java.time.ZoneId.systemDefault())
            .format(java.time.format.DateTimeFormatter.ofPattern("dd.MM.yyyy HH:mm"))
        state = state.copy(igdbStatus = if (value.valid()) "Direkte IGDB-Suche verfügbar bis $date. Internet erforderlich."
            else if (state.local) LOCAL_TOKEN_EXPIRED
            else "IGDB-Zugang abgelaufen. Zum Erneuern mit dem Server verbinden.")
    }

    private suspend fun prepareIgdb(): IgdbCredentials? {
        val cached = cachedIgdb()
        // Renew near expiry while connected, but retain the existing token on provisioning failure.
        if (cached != null && cached.expiresAt - System.currentTimeMillis() > 86_400_000) {
            showIgdbExpiry(cached)
            return cached
        }
        return try {
            val account = owner ?: return null
            val requestedAt = System.currentTimeMillis()
            val json = api!!.igdbCredentials()
            val credentials = IgdbCredentials.fromServer(account, json, requestedAt)
            withContext(Dispatchers.IO) { igdbStore.write(listOf(credentials.encode())) }
            showIgdbExpiry(credentials)
            credentials
        } catch (error: CancellationException) { throw error }
        catch (error: Exception) {
            if (cached?.valid() == true) { showIgdbExpiry(cached); cached }
            else {
                state = state.copy(igdbStatus = if (error is IllegalStateException) error.message.orEmpty()
                    else "IGDB-Zugang nicht verfügbar. Server verbinden/aktualisieren und Twitch-Konfiguration prüfen.")
                null
            }
        }
    }

    fun search(query: String, year: String, gameType: IgdbGameType = IgdbGameType.ALL) =
        searchIgdb(query, year, gameType) { searchResults = it }

    internal fun searchForGameLink(query: String, year: String, gameType: IgdbGameType) =
        searchIgdb(query, year, gameType) { linkSearchResults = it }

    internal fun clearLinkSearch() { linkSearchResults = emptyList() }

    private fun searchIgdb(query: String, year: String, gameType: IgdbGameType, publish: (List<Game>) -> Unit) {
        if (query.isBlank() || query.trim().length > 200 || (year.isNotEmpty() && (year.toIntOrNull() !in 1900..2100))) {
            state = state.copy(error = "Bitte gib einen Titel (maximal 200 Zeichen) und optional ein gültiges Release-Jahr von 1900 bis 2100 ein.")
            return
        }
        action {
            publish(emptyList())
            val cached = cachedIgdb()
            val credentials = if (cached?.valid() == true) cached else if (state.local) null else prepareIgdb()
            if (state.local && cached != null && credentials == null) showIgdbExpiry(cached)
            if (credentials == null) {
                state = state.copy(error = state.igdbStatus)
                return@action
            }
            showIgdbExpiry(credentials)
            try {
                publish(withContext(Dispatchers.IO) { igdb.search(credentials, query.trim(), year, gameType) })
            } catch (error: CancellationException) { throw error }
            catch (error: IgdbException) {
                if (error.expired) {
                    if (state.local) invalidateLocalIgdb(credentials)
                    else {
                        withContext(Dispatchers.IO) { igdbStore.write(emptyList()) }
                        state = state.copy(igdbStatus = error.message.orEmpty())
                    }
                }
                state = state.copy(error = if (state.local && error.expired) LOCAL_TOKEN_EXPIRED else error.message)
            } catch (_: IOException) {
                state = state.copy(error = if (state.local) "IGDB ist nicht erreichbar. Prüfe deine Internetverbindung."
                    else "IGDB ist nicht erreichbar. Prüfe deine Internetverbindung. Dein Sammlungs-Login bleibt erhalten.")
            } catch (_: Exception) {
                state = state.copy(error = "Die IGDB-Suche konnte nicht verarbeitet werden. Prüfe Titel oder numerische IGDB-ID.")
            }
        }
    }
    private fun resetFriendNotifications() {
        owner?.let(friendNotifications::clear)
        incomingFriendCount = 0
        supportsFriendRequests = false
    }

    private fun updateFriendNotifications(account: String, entries: List<Friend>) {
        val requests = entries.filter { it.incoming && it.status == "pending" }.map { it.id.toString() }.toSet()
        incomingFriendCount = requests.size
        friendNotifications.update(account, requests)
    }

    internal suspend fun checkFriendRequests() {
        val account = friendNotificationAccount ?: return
        val client = coverClient ?: return
        if (state.busy || friends.loading) return
        val revision = friendRequestRevision
        try {
            val entries = withContext(Dispatchers.IO) { client.friends() }
            if (account == friendNotificationAccount && client === coverClient && !state.busy &&
                revision == friendRequestRevision) {
                updateFriendNotifications(account, entries)
                if (friends.loaded && friends.error == null) friends = friends.copy(friends = entries)
            }
        } catch (error: CancellationException) {
            throw error
        } catch (error: ApiException) {
            if (error.status in listOf(401, 403) && account == friendNotificationAccount &&
                client === coverClient && !state.busy && revision == friendRequestRevision) {
                incomingFriendCount = 0
                friendNotifications.clear(account)
            }
        } catch (_: IOException) {
            // A temporary network error does not change the last confirmed state.
        } catch (_: org.json.JSONException) {
            // An incomplete response is not an authoritative empty request list.
        }
    }

    fun closeFriends() {
        friendRequestRevision++
        friendsJob?.cancel()
        friendsJob = null
        friends = FriendsState()
    }

    private fun friendsAction(updateRequests: Boolean = true, block: suspend (ApiClient) -> FriendsState) {
        if (state.busy || friends.loading || owner == null) return
        val client = api ?: return
        val requestedOwner = owner
        friendRequestRevision++
        friends = friends.copy(loading = true, error = null, message = null, library = null)
        friendsJob = viewModelScope.launch {
            try {
                val result = withContext(Dispatchers.IO) { block(client) }
                if (owner == requestedOwner && api === client) {
                    friends = result
                    if (updateRequests && requestedOwner == friendNotificationAccount && requestedOwner != null) {
                        updateFriendNotifications(requestedOwner, result.friends)
                    }
                }
            } catch (error: CancellationException) { throw error }
            catch (error: Exception) {
                if (owner == requestedOwner && api === client) friends = friends.copy(loading = false, library = null,
                    error = when (error) {
                        is ApiException -> if (error.status == 401) "Deine Sitzung ist abgelaufen. Bitte verbinde dich erneut."
                            else if (error.status == 404) "Konto oder Anfrage nicht gefunden. Bei einem älteren Server ist ein Serverupdate erforderlich."
                            else error.message.orEmpty()
                        is SSLException -> "Das Serverzertifikat konnte nicht geprüft werden."
                        is IOException -> "Der Server ist nicht erreichbar. Bitte aktualisiere die Liste vor einem erneuten Versuch; eine gesendete Aktion könnte bereits ausgeführt sein."
                        else -> "Die Antwort konnte nicht verarbeitet werden. Bitte aktualisiere den Server und die Liste."
                    })
            }
        }
    }

    fun loadFriends() = friendsAction { FriendsState(friends = it.friends(), loaded = true) }
    fun inviteFriend(username: String) = friendsAction {
        it.inviteFriend(username)
        FriendsState(friends = it.friends(), loaded = true, message = "Anfrage gesendet. Die Freigabe beginnt erst nach Annahme.")
    }
    fun acceptFriend(id: Int) = friendsAction {
        it.acceptFriend(id)
        FriendsState(friends = it.friends(), loaded = true, message = "Freundschaft bestätigt. Eure Sammlungen sind jetzt gegenseitig sichtbar.")
    }
    fun removeFriend(id: Int) = friendsAction {
        it.removeFriend(id)
        FriendsState(friends = it.friends(), loaded = true, message = "Freundschaft oder Anfrage entfernt.")
    }
    fun showFriendLibrary(id: Int) {
        val entries = friends.friends
        friendsAction(updateRequests = false) { FriendsState(friends = entries, loaded = true, library = it.friendLibrary(id)) }
    }

    private fun resetDiscovery() {
        discoveryJob?.cancel()
        discoveryJob = null
        discoveryLoadedAt = 0
        discovery = DiscoveryState()
    }

    fun loadDiscovery(force: Boolean = false) {
        if (state.busy || discovery.loading || owner == null) return
        if (!force && (discovery.error != null || System.currentTimeMillis() - discoveryLoadedAt < 86_400_000)) return
        val client = api
        if (client == null) {
            discovery = discovery.copy(error = "Bitte verbinde dich zuerst mit dem Server.")
            return
        }
        val requestedOwner = owner
        discovery = discovery.copy(loading = true, error = null)
        discoveryJob = viewModelScope.launch {
            try {
                val feed = withContext(Dispatchers.IO) { client.discover() }
                if (owner == requestedOwner && api === client) {
                    discoveryLoadedAt = System.currentTimeMillis()
                    discovery = DiscoveryState(feed = feed)
                }
            } catch (error: CancellationException) { throw error }
            catch (error: Exception) {
                if (owner == requestedOwner && api === client) {
                    val message = when (error) {
                        is ApiException -> if (error.status == 401) "Deine Sitzung ist abgelaufen. Bitte verbinde dich erneut mit dem Server." else error.message.orEmpty()
                        is SSLException -> "Das Serverzertifikat konnte nicht geprüft werden."
                        is IOException -> "Aktuell beliebte Spiele sind nicht erreichbar. Bitte versuche es später erneut."
                        else -> "Die Rangliste konnte nicht verarbeitet werden. Bitte aktualisiere den Server."
                    }
                    discovery = discovery.copy(loading = false, error = message)
                }
            }
        }
    }

    fun addDiscovered(game: Game) {
        if (state.busy) return
        val existing = state.games.firstOrNull { it.igdbId == game.igdbId }
        if (existing != null) showGame(existing) else showGame(state.gameDefaults.applyTo(game, state.platforms), editing = true)
    }

    fun clearSearch() { searchResults = emptyList() }
    fun clearError() { state = state.copy(error = null) }
    private fun cachedDefaults(account: String): GameDefaults = runCatching {
        GameDefaults.fromJson(preferences.getString("game_defaults:$account", null)?.let(::JSONObject))
    }.getOrDefault(GameDefaults())

    fun saveGameDefaults(values: GameDefaults) = action {
        state = state.copy(defaultsMessage = null)
        check(state.localReady || (state.connected && state.supportsGameDefaults)) {
            "Zum Speichern der Standardwerte bitte mit einem aktuellen Server verbinden."
        }
        val account = checkNotNull(owner)
        val saved = if (state.local) values else withContext(Dispatchers.IO) { api!!.saveGameDefaults(values) }
        preferences.edit { putString("game_defaults:$account", saved.json().toString()) }
        state = state.copy(gameDefaults = saved, defaultsMessage = "Standardwerte gespeichert.")
    }

    fun setShowCoverStatus(value: Boolean) {
        preferences.edit { putBoolean("show_cover_status", value) }
        state = state.copy(showCoverStatus = value)
    }

    fun setTitleInsideCover(value: Boolean) {
        preferences.edit { putBoolean("title_inside_cover", value) }
        state = state.copy(titleInsideCover = value)
    }

    fun setPostersPerRow(value: Int) {
        val count = value.coerceIn(1, 3)
        preferences.edit { putInt("posters_per_row", count) }
        state = state.copy(postersPerRow = count)
    }
    fun setTheme(value: String) {
        if (value !in setOf("cinematic", "editorial")) return
        preferences.edit { putString("native_theme", value) }
        state = state.copy(theme = value)
    }
}
