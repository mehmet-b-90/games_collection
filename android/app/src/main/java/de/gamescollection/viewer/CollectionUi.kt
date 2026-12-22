@file:OptIn(androidx.compose.material3.ExperimentalMaterial3Api::class)

package de.gamescollection.viewer

import org.json.JSONObject

import android.content.ActivityNotFoundException
import android.content.Intent
import android.net.Uri
import android.widget.Toast
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.pager.HorizontalPager
import androidx.compose.foundation.pager.PagerDefaults
import androidx.compose.foundation.pager.rememberPagerState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.automirrored.filled.ArrowForward
import androidx.compose.material.icons.automirrored.filled.ExitToApp
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.saveable.rememberSaveableStateHolder
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.luminance
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalSoftwareKeyboardController
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.hideFromAccessibility
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import androidx.compose.ui.window.DialogWindowProvider
import androidx.compose.ui.window.Popup
import androidx.compose.ui.window.PopupProperties
import androidx.activity.ComponentActivity
import androidx.activity.compose.LocalActivity
import androidx.activity.SystemBarStyle
import androidx.activity.enableEdgeToEdge
import androidx.core.net.toUri
import androidx.core.view.WindowCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import java.util.Locale
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

private val DarkColors = darkColorScheme(
    primary = Color(0xFFAA9BFF), onPrimary = Color(0xFF251457),
    primaryContainer = Color(0xFF493694), onPrimaryContainer = Color(0xFFECE7FF),
    background = Color(0xFF101720), onBackground = Color(0xFFF3F4FC),
    surface = Color(0xFF1A2534), onSurface = Color(0xFFF3F4FC),
    surfaceVariant = Color(0xFF263349), onSurfaceVariant = Color(0xFFB8C2D5),
    outline = Color(0xFF526079)
)
private val EditorialColors = lightColorScheme(
    primary = Color(0xFFA63E29), onPrimary = Color.White,
    primaryContainer = Color(0xFFFFDAD0), onPrimaryContainer = Color(0xFF5C1708),
    background = Color(0xFFF5F0E7), onBackground = Color(0xFF29251F),
    surface = Color(0xFFFFFBF5), onSurface = Color(0xFF29251F),
    surfaceVariant = Color(0xFFECE4D7), onSurfaceVariant = Color(0xFF655C51),
    outline = Color(0xFF897F72)
)

private val WindowInsets.Companion.systemBarsAndCutout: WindowInsets
    @Composable get() = systemBars.union(displayCutout)

@Composable fun CollectionApp(model: CollectionViewModel, requestedFriendAccount: String?,
    consumeFriendRequest: () -> Unit) {
    val state = model.state
    val friendAccount = model.friendNotificationAccount
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    LaunchedEffect(model, lifecycle, friendAccount, state.busy) {
        if (friendAccount != null && !state.busy) lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            while (true) {
                model.checkFriendRequests()
                delay(30_000)
            }
        }
    }
    val wishlist = key(state.server, state.username, state.local, model.coverClient) {
        val scope = rememberCoroutineScope()
        remember { Wishlist(model.coverClient, scope, model.takeIf { state.local }) }
    }
    var wishTab by rememberSaveable(state.server, state.username) { mutableStateOf(false) }
    val activity = LocalActivity.current as? ComponentActivity
    LaunchedEffect(activity, state.theme) {
        val style = if (state.theme == "editorial") SystemBarStyle.light(android.graphics.Color.TRANSPARENT, android.graphics.Color.TRANSPARENT)
            else SystemBarStyle.dark(android.graphics.Color.TRANSPARENT)
        activity?.enableEdgeToEdge(statusBarStyle = style, navigationBarStyle = style)
    }
    CollectionTheme(model.coverClient, if (state.theme == "editorial") EditorialColors else DarkColors) {
        Surface(modifier = Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
            var serverDialog by rememberSaveable { mutableStateOf(false) }
            var serverSetup by rememberSaveable { mutableStateOf(false) }
            var localSetup by rememberSaveable { mutableStateOf(false) }
            var igdbSettingsOpen by rememberSaveable { mutableStateOf(false) }
            var queueOpen by rememberSaveable(state.server, state.username, state.administrationOnly) { mutableStateOf(false) }
            var friendsOpen by rememberSaveable(state.server, state.username, state.administrationOnly) { mutableStateOf(false) }
            var settingsOpen by rememberSaveable(state.server, state.username, state.administrationOnly) { mutableStateOf(false) }
            var securityOpen by remember(state.server, state.username, state.administrationOnly) { mutableStateOf(false) }
            var avatarOpen by rememberSaveable(state.server, state.username, state.administrationOnly) { mutableStateOf(false) }
            var steamOpen by rememberSaveable(state.server, state.username, state.administrationOnly) { mutableStateOf(false) }
            var playStationOpen by rememberSaveable(state.server, state.username, state.administrationOnly) { mutableStateOf(false) }
            // Never retain a previous account's detail view or drafts across a login/server change.
            var tab by rememberSaveable(state.server, state.username, state.administrationOnly) { mutableIntStateOf(0) }
            var filtersOpen by rememberSaveable(state.server, state.username, state.administrationOnly) { mutableStateOf(false) }
            var searchOpen by rememberSaveable(state.server, state.username, state.administrationOnly) { mutableStateOf(false) }
            var recommendationOpen by rememberSaveable(state.server, state.username, state.administrationOnly) { mutableStateOf(false) }
            val pageState = rememberSaveableStateHolder()
            LaunchedEffect(tab, state.busy, state.server, state.username) {
                if (tab == 3 && state.username != null && !state.busy) model.loadDiscovery()
            }
            LaunchedEffect(friendsOpen, state.server, state.username, state.busy) {
                if (friendsOpen && state.username != null && !state.busy && !model.friends.loaded
                    && !model.friends.loading && model.friends.error == null) model.loadFriends()
            }
            LaunchedEffect(requestedFriendAccount, friendAccount, state.busy) {
                if (requestedFriendAccount != null && friendAccount != null && !state.busy) {
                    if (requestedFriendAccount == friendAccount) {
                        tab = 2
                        friendsOpen = true
                        model.loadFriends()
                    }
                    consumeFriendRequest()
                }
            }
            val filter = model.filter
            val sort = model.sort
            val selected = model.editor.game.takeIf { model.editor.open }
            val edit = model.editor.editing
            val adding = model.editor.adding && model.editor.open
            var linkSearchOpen by rememberSaveable(state.server, state.username, selected?.id) { mutableStateOf(false) }

            if (state.local && !state.localReady) {
                Box(Modifier.fillMaxSize().safeDrawingPadding(), contentAlignment = Alignment.Center) {
                    if (state.busy) CircularProgressIndicator()
                    else Text("Die lokale Sammlung ist derzeit nicht verfügbar.", Modifier.padding(24.dp))
                }
            } else if (!state.local && serverSetup) {
                BackHandler(state.server.isEmpty() && !state.busy) { serverSetup = false }
                ServerScreen(state, model::connect, onConnected = { serverSetup = false },
                    onCancel = if (state.server.isEmpty()) ({ serverSetup = false }) else null)
            } else if (!state.local && state.server.isEmpty()) {
                ModeSelection(state.busy, { localSetup = true }, { serverSetup = true })
                if (localSetup) FullScreenDialog("IGDB-Zugang einrichten", !state.busy, { localSetup = false }) {
                    LocalIgdbForm(state.busy, null, model::startLocal, skip = { model.startLocal() })
                }
            } else if (!state.local && state.username == null) {
                LoginScreen(state, model::login, model::loginTotp, model::cancelTotpLogin, { model.connect() }, { serverDialog = true })
            } else if (state.administrationOnly) {
                AdministrationScreen(state, { serverDialog = true }, { securityOpen = true }, model::logout)
            } else {
                Scaffold(
                    containerColor = MaterialTheme.colorScheme.background,
                    contentWindowInsets = WindowInsets.safeDrawing,
                    topBar = {
                        TopAppBar(title = {
                            Column {
                                Text("Games Collection", fontWeight = FontWeight.Bold, fontSize = 18.sp,
                                    maxLines = 1, overflow = TextOverflow.Ellipsis)
                                if (!state.local) Text("Hallo, ${state.username}", fontSize = 12.sp,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 1, overflow = TextOverflow.Ellipsis)
                            }
                        }, actions = {
                            if (tab == 0) {
                                IconButton(onClick = { recommendationOpen = true }) {
                                    Icon(NativeIcons.Dice, "Was soll ich spielen?", tint = MaterialTheme.colorScheme.onSurface)
                                }
                                IconButton(onClick = { searchOpen = true }) {
                                    Icon(Icons.Default.Search, "Sammlung durchsuchen",
                                        tint = if (filter.query.isNotEmpty()) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurface)
                                }
                            }
                            if (!state.local && tab == 3) IconButton(onClick = { model.loadDiscovery(force = true) }, enabled = !state.busy && !model.discovery.loading) {
                                Icon(Icons.Default.Refresh, "Beliebte Spiele aktualisieren")
                            } else if (!state.local) IconButton(onClick = model::refresh, enabled = !state.busy) { Icon(Icons.Default.Refresh, "Änderungen synchronisieren") }
                        }, colors = TopAppBarDefaults.topAppBarColors(containerColor = MaterialTheme.colorScheme.background),
                            windowInsets = WindowInsets.systemBarsAndCutout.only(WindowInsetsSides.Top + WindowInsetsSides.Horizontal))
                    },
                    bottomBar = {
                        NavigationBar(containerColor = MaterialTheme.colorScheme.surface, tonalElevation = 0.dp,
                            windowInsets = WindowInsets.systemBarsAndCutout.only(WindowInsetsSides.Bottom + WindowInsetsSides.Horizontal)) {
                            NavItem("Sammlung", NativeIcons.Library, tab == 0) { tab = 0 }
                            NavItem("Entdecken", NativeIcons.Discover, tab == 3) {
                                tab = 3; searchOpen = false
                                if (state.local) wishlist.refresh()
                            }
                            NavItem("Filter", NativeIcons.Filters, tab == 0 && filter.active) { tab = 0; filtersOpen = true }
                            NavItem("Statistik", NativeIcons.Statistics, tab == 1) { tab = 1 }
                            NavItem("Profil", Icons.Default.Person, tab == 2) { tab = 2 }
                        }
                    },
                    floatingActionButton = {
                        if (tab == 0) FloatingActionButton(onClick = model::showSearch,
                            // Material 3 measures this slot with insets, but places it at the window edge.
                            modifier = Modifier.windowInsetsPadding(WindowInsets.systemBarsAndCutout.only(WindowInsetsSides.End)),
                            containerColor = MaterialTheme.colorScheme.primaryContainer) { Icon(Icons.Default.Add, "Spiel hinzufügen") }
                    }
                ) { padding ->
                    Column(Modifier.padding(padding).consumeWindowInsets(padding).fillMaxSize()) {
                        if (!state.local && (!state.connected || state.queue.isNotEmpty())) {
                            Row(Modifier.fillMaxWidth().padding(horizontal = 12.dp), verticalAlignment = Alignment.CenterVertically) {
                                Text(if (state.queue.isEmpty()) "Offline · lokal gespeicherte Sammlung"
                                    else "${state.queue.size} Änderungen ausstehend", modifier = Modifier.weight(1f), fontSize = 12.sp)
                                if (state.queue.isNotEmpty()) TextButton(onClick = { queueOpen = true }) { Text("Details") }
                                TextButton(onClick = model::refresh, enabled = !state.busy) { Text("Synchronisieren") }
                            }
                        }
                        Box(Modifier.weight(1f)) {
                        pageState.SaveableStateProvider("${state.server}|${state.username}|$tab") {
                        when (tab) {
                            0 -> LibraryScreen(state, model.visibleGames, sort, model::changeSort,
                                model::changeStatus) { model.showGame(it) }
                            3 -> if (state.local) WishlistScreen(wishlist, state.games, model::addDiscovered)
                            else Column {
                                Row {
                                    FilterChip(selected = !wishTab, onClick = { wishTab = false }, label = { Text("Aktuell beliebt") })
                                    Spacer(Modifier.width(8.dp))
                                    FilterChip(selected = wishTab, onClick = { wishTab = true; wishlist.refresh() }, label = { Text("Wunschliste") })
                                }
                                if (wishTab) WishlistScreen(wishlist, state.games, model::addDiscovered)
                                else DiscoveryScreen(wishlist, model.discovery, state, { model.loadDiscovery(force = true) }, model::addDiscovered)
                            }
                            1 -> StatisticsScreen(state.summary)
                            else -> ProfileScreen(state, model.incomingFriendCount, {
                                settingsOpen = true
                                if (!state.local) model.refreshServerSettings()
                            }, { friendsOpen = true }, model::logout, {
                                model.clearError()
                                avatarOpen = true
                            })
                        }
                        }
                        if (state.busy) LinearProgressIndicator(Modifier.fillMaxWidth().align(Alignment.TopCenter))
                        }
                    }
                }
            }

            if (friendsOpen && state.username != null && !state.administrationOnly) FullScreenDialog("Freunde", true, {
                if (model.friends.library != null) model.loadFriends()
                else { friendsOpen = false; model.closeFriends() }
            }) {
                FriendsScreen(model.friends, model::loadFriends, model::inviteFriend, model::acceptFriend,
                    model::removeFriend, model::showFriendLibrary, model::loadFriends)
            }
            if (queueOpen && state.username != null) QueueDialog(state, model::discardQueued, { queueOpen = false })
            if (avatarOpen && state.username != null && state.avatarPresets.isNotEmpty()) {
                ProfileAvatarEditor(state, { change -> model.saveProfileAvatar(change) { avatarOpen = false } },
                    { avatarOpen = false })
            }
            if (settingsOpen && state.hasCollection) SettingsDialog(
                model, state, model::setTheme, model::setPostersPerRow, model::setShowCoverStatus,
                model::setTitleInsideCover, model::saveGameDefaults,
                { serverDialog = true }, { steamOpen = true }, { playStationOpen = true }, { securityOpen = true },
                { igdbSettingsOpen = true }, { settingsOpen = false })
            if (securityOpen && state.username != null) SecurityDialog(model.securityClient) { securityOpen = false }
            if (settingsOpen && steamOpen && state.username != null && state.steamImportOffered == true) {
                SteamDialog(model) { steamOpen = false }
            }
            if (settingsOpen && playStationOpen && state.username != null && state.supportsPlayStation) {
                PlayStationDialog(model) { playStationOpen = false }
            }
            if (serverDialog) Dialog(onDismissRequest = { if (!state.busy) serverDialog = false }) {
                Surface(shape = RoundedCornerShape(24.dp)) {
                    ServerScreen(state, model::connect, onConnected = { serverDialog = false },
                        onCancel = { serverDialog = false })
                }
            }
            if (filtersOpen && state.hasCollection) ModalBottomSheet(onDismissRequest = { filtersOpen = false },
                contentWindowInsets = { WindowInsets.safeDrawing }) {
                FilterPanel(state, filter, model.visibleGames.size, model::changeFilter, { filtersOpen = false })
            }
            if (searchOpen && state.hasCollection && tab == 0) CollectionSearchPopup(
                query = filter.query,
                changeQuery = { model.changeFilter(filter.copy(query = it)) },
                matches = model.visibleGames.size,
                close = { searchOpen = false }
            )
            if (recommendationOpen && state.hasCollection && !state.administrationOnly && tab == 0) {
                RecommendationDialog(state.games, state.busy, state.genreMessage,
                    close = { recommendationOpen = false }, openGame = { game ->
                        recommendationOpen = false
                        model.showGame(game)
                    })
            }
            val openIgdbSettings = { igdbSettingsOpen = true }
            if (adding && state.hasCollection) SearchDialog(wishlist, state, model.searchResults, model::search,
                model::dismissEditor, model::selectSearchResult, configureIgdb = openIgdbSettings)
            if (state.hasCollection) WishlistEvents(wishlist,
                state.supportsWishlist && (state.local || model.coverClient != null),
                if (state.local) LOCAL_OWNER else state.server + "|" + state.username)
            selected?.takeIf { state.hasCollection }?.let { game ->
                val collectionPage = if (tab == 0 && !edit && !adding && model.editor.pending == null) {
                    remember(game.id, model.visibleGames, state.queue) { model.collectionDetailPage(game.id) }
                } else null
                GameDialog(game, state, edit, model.editor.pending != null, model::startEditing,
                    model::dismissEditor, model::changeDraft, model::pickCover, model::save, { model.delete(game) }, model::retryWrite,
                    collectionPage = collectionPage, browse = model::browseCollection, saveCopies = model::saveCopies,
                    metadataClient = model.coverClient, cacheAddons = model::cacheGameAddons,
                    localMetadata = model.takeIf { state.local }, searchForLink = { model.clearLinkSearch(); linkSearchOpen = true })
                if (edit && linkSearchOpen && game.igdbId == null) {
                    SearchDialog(wishlist, state, model.linkSearchResults, model::searchForGameLink,
                        close = { linkSearchOpen = false; model.clearLinkSearch() },
                        select = { if (model.linkDraftToIgdb(it)) linkSearchOpen = false }, linkTitle = game.title,
                        configureIgdb = openIgdbSettings)
                }
            }
            if (igdbSettingsOpen && state.localReady) FullScreenDialog("IGDB-Zugang", !state.busy, { igdbSettingsOpen = false }) {
                LocalIgdbForm(state.busy, state.igdbStatus, { clientId, token ->
                    model.saveLocalIgdb(clientId, token) { igdbSettingsOpen = false }
                })
            }
            state.error?.let { message ->
                AlertDialog(onDismissRequest = model::clearError, title = { Text("Hinweis") },
                    text = { Text(message) }, confirmButton = { TextButton(onClick = model::clearError) { Text("OK") } })
            }
            BackHandler(enabled = state.hasCollection && tab != 0 && selected == null && !adding && !filtersOpen) { tab = 0 }
            WhatsNewOnLaunch()
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable private fun AdministrationScreen(state: ViewerState, changeServer: () -> Unit, openSecurity: () -> Unit, logout: () -> Unit) {
    val context = LocalContext.current
    Scaffold(contentWindowInsets = WindowInsets.safeDrawing, topBar = {
        TopAppBar(title = { Text("Games Collection") },
            windowInsets = WindowInsets.systemBarsAndCutout.only(WindowInsetsSides.Top + WindowInsetsSides.Horizontal))
    }) { padding ->
        Column(
            Modifier.padding(padding).consumeWindowInsets(padding).fillMaxSize().verticalScroll(rememberScrollState()).padding(24.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp),
        ) {
            Text("Serververwaltung", style = MaterialTheme.typography.headlineLarge, fontWeight = FontWeight.Bold)
            Text(state.username.orEmpty(), style = MaterialTheme.typography.titleMedium)
            Text(state.server, color = MaterialTheme.colorScheme.onSurfaceVariant)
            Button(onClick = { openBrowser(context, state.server.trimEnd('/') + "/admin") }, enabled = !state.busy) {
                Text("Verwaltung im Browser öffnen")
            }
            OutlinedCard(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(16.dp)) {
                if (state.supportsTotp) {
                    ProfileAction("Sicherheit", Icons.Default.Lock, !state.busy, onClick = openSecurity)
                    HorizontalDivider(Modifier.padding(start = 52.dp, end = 16.dp))
                }
                ProfileAction("Server wechseln", Icons.Default.Settings, !state.busy, onClick = changeServer)
                HorizontalDivider(Modifier.padding(start = 52.dp, end = 16.dp))
                ProfileAction("Abmelden", Icons.AutoMirrored.Filled.ExitToApp, !state.busy, emphasize = true, onClick = logout)
            }
        }
    }
}

@Composable private fun RowScope.NavItem(label: String, icon: ImageVector, active: Boolean, onClick: () -> Unit) {
    NavigationBarItem(
        selected = active,
        onClick = onClick,
        icon = { Icon(icon, null, modifier = Modifier.size(24.dp)) },
        label = { Text(label, maxLines = 1, overflow = TextOverflow.Ellipsis) },
        colors = NavigationBarItemDefaults.colors(
            selectedIconColor = MaterialTheme.colorScheme.onPrimaryContainer,
            selectedTextColor = MaterialTheme.colorScheme.primary,
            indicatorColor = MaterialTheme.colorScheme.primaryContainer,
            unselectedIconColor = MaterialTheme.colorScheme.onSurfaceVariant,
            unselectedTextColor = MaterialTheme.colorScheme.onSurfaceVariant
        )
    )
}

@Composable private fun CollectionSearchPopup(query: String, changeQuery: (String) -> Unit, matches: Int, close: () -> Unit) {
    val focusRequester = remember { FocusRequester() }
    val keyboard = LocalSoftwareKeyboardController.current
    val safeDrawing = WindowInsets.safeDrawing
    val top = safeDrawing.asPaddingValues().calculateTopPadding() + 72.dp
    val offset = with(LocalDensity.current) { top.roundToPx() }
    Popup(alignment = Alignment.TopCenter, offset = IntOffset(0, offset), onDismissRequest = { keyboard?.hide(); close() },
        properties = PopupProperties(focusable = true)) {
        Surface(modifier = Modifier.padding(safeDrawing.only(WindowInsetsSides.Horizontal).asPaddingValues())
            .padding(horizontal = 16.dp).widthIn(max = 560.dp).fillMaxWidth(),
            shape = RoundedCornerShape(24.dp), color = MaterialTheme.colorScheme.surface,
            tonalElevation = 6.dp, shadowElevation = 16.dp) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                FormTextField(query, changeQuery, label = "Sammlung durchsuchen",
                    modifier = Modifier.fillMaxWidth().focusRequester(focusRequester),
                    leadingIcon = { Icon(Icons.Default.Search, null) },
                    trailingIcon = {
                        if (query.isNotEmpty()) IconButton(onClick = { changeQuery("") }) {
                            Icon(Icons.Default.Clear, "Suchtext löschen")
                        }
                    },
                    singleLine = true,
                    keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search),
                    keyboardActions = KeyboardActions(onSearch = { keyboard?.hide(); close() }))
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                    Text("$matches Titel", modifier = Modifier.weight(1f), color = MaterialTheme.colorScheme.onSurfaceVariant,
                        style = MaterialTheme.typography.labelMedium)
                    TextButton(onClick = { keyboard?.hide(); close() }) { Text("Fertig") }
                }
            }
        }
        LaunchedEffect(Unit) {
            // The popup has its own composition; wait until its input is attached before requesting focus.
            withFrameNanos { }
            focusRequester.requestFocus()
            keyboard?.show()
        }
    }
}

@Composable internal fun BrandIcon(size: Dp) {
    Image(painterResource(R.drawable.brand_icon), contentDescription = null,
        modifier = Modifier.size(size).clip(RoundedCornerShape(12.dp)))
}

@Composable private fun ServerScreen(
    state: ViewerState,
    onConnect: (String, Boolean, String?) -> Unit,
    onConnected: () -> Unit,
    onCancel: (() -> Unit)? = null
) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var address by rememberSaveable { mutableStateOf(state.server) }
    var allowHttp by rememberSaveable { mutableStateOf(state.server.startsWith("http://")) }
    var allowCertificate by rememberSaveable { mutableStateOf(state.serverCertificate != null) }
    var certificate by rememberSaveable { mutableStateOf(state.serverCertificate) }
    var certificateServer by rememberSaveable { mutableStateOf(state.server.takeIf { certificate != null }) }
    var loadingCertificate by remember { mutableStateOf(false) }
    var certificateError by rememberSaveable { mutableStateOf<String?>(null) }
    var connecting by rememberSaveable { mutableStateOf(false) }
    val httpsAddress = runCatching { ServerAddress.normalize(address, allowHttp) }.getOrNull()
        ?.takeIf { it.startsWith("https://") }
    val selectedCertificate = certificate.takeIf { httpsAddress != null && httpsAddress == certificateServer }
    val enabled = !state.busy && !loadingCertificate
    val pickCertificate = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null && httpsAddress != null && allowCertificate) {
            loadingCertificate = true
            certificateError = null
            scope.launch {
                try {
                    certificate = withContext(Dispatchers.IO) {
                        context.contentResolver.openInputStream(uri)?.use(ServerCertificate::read)
                            ?: error("Datei nicht verfügbar")
                    }
                    certificateServer = httpsAddress
                } catch (error: CancellationException) {
                    throw error
                } catch (_: Exception) {
                    certificateError = "Wähle ein gültiges öffentliches X.509-Zertifikat im PEM- oder DER-Format."
                } finally {
                    loadingCertificate = false
                }
            }
        }
    }
    LaunchedEffect(connecting, state.busy, state.connected, state.error) {
        if (connecting && !state.busy) {
            connecting = false
            if (state.connected && state.error == null) onConnected()
        }
    }
    Column(Modifier.safeDrawingPadding().verticalScroll(rememberScrollState()).padding(24.dp)
        .widthIn(max = 560.dp), verticalArrangement = Arrangement.spacedBy(18.dp)) {
        Spacer(Modifier.height(20.dp))
        BrandIcon(48.dp)
        Text("Deine Sammlung.\nÜberall dabei.", style = MaterialTheme.typography.headlineLarge, fontWeight = FontWeight.Bold)
        Text("Verbinde die App mit deinem Games-Collection-Server.", color = MaterialTheme.colorScheme.onSurfaceVariant)
        FormTextField(address, { address = it }, modifier = Modifier.fillMaxWidth(), label = "Serveradresse",
            placeholder = "https://games.example.org", singleLine = true, enabled = enabled,
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Uri))
        Column {
            ServerOption("HTTP für lokale Tests zulassen", allowHttp, enabled) { allowHttp = it }
            ServerOption("Eigenes Zertifikat zulassen", allowCertificate, enabled) { allowCertificate = it }
            if (allowCertificate) {
                Text(if (httpsAddress == null) "Gib eine HTTPS-Serveradresse ein."
                    else "Wähle das öffentliche Zertifikat deines Servers oder deiner eigenen Zertifizierungsstelle.",
                    style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                TextButton(onClick = { pickCertificate.launch(arrayOf("*/*")) }, enabled = enabled && httpsAddress != null) {
                    Text(if (selectedCertificate == null) "Zertifikat auswählen" else "Ausgewähltes Zertifikat ersetzen")
                }
                certificateError?.let { Text(it, color = MaterialTheme.colorScheme.error) }
            }
        }
        Text("Bei HTTP werden Anmeldedaten unverschlüsselt übertragen. Nutze möglichst HTTPS. Gib im WLAN die Adresse deines Servers an, nicht localhost.",
            style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        Button(onClick = {
            connecting = true
            onConnect(address, allowHttp, selectedCertificate.takeIf { allowCertificate })
        }, enabled = enabled && address.isNotBlank() && (!allowCertificate || selectedCertificate != null),
            modifier = Modifier.fillMaxWidth()) { Text("Verbinden") }
        if (onCancel != null) TextButton(onClick = onCancel, enabled = enabled) { Text("Abbrechen") }
        if (!enabled) LinearProgressIndicator(Modifier.fillMaxWidth())
    }
}

@Composable private fun ServerOption(label: String, checked: Boolean, enabled: Boolean, change: (Boolean) -> Unit) {
    Row(Modifier.fillMaxWidth().heightIn(min = 48.dp)
        .toggleable(checked, enabled = enabled, role = Role.Checkbox, onValueChange = change),
        verticalAlignment = Alignment.CenterVertically) {
        Checkbox(checked, onCheckedChange = null, modifier = Modifier.padding(horizontal = 12.dp), enabled = enabled)
        Text(label, style = MaterialTheme.typography.bodyMedium)
    }
}

@Composable private fun LoginScreen(state: ViewerState, login: (String, String, Boolean) -> Unit,
    submitCode: (String) -> Unit, cancelCode: () -> Unit, retry: () -> Unit, changeServer: () -> Unit) {
    val context = LocalContext.current
    var username by rememberSaveable { mutableStateOf("") }
    // Password is deliberately not saveable or persisted.
    var password by remember { mutableStateOf("") }
    var rememberLogin by rememberSaveable { mutableStateOf(true) }
    Box(Modifier.fillMaxSize().safeDrawingPadding(), contentAlignment = Alignment.Center) {
        Column(Modifier.widthIn(max = 480.dp).fillMaxWidth().verticalScroll(rememberScrollState()).padding(28.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp)) {
            BrandIcon(52.dp)
            Text(if (state.totpRequired) "Zwei-Faktor-Anmeldung" else "Willkommen zurück",
                style = MaterialTheme.typography.headlineLarge, fontWeight = FontWeight.Bold)
            Text(state.server.toUri().authority.orEmpty(), color = MaterialTheme.colorScheme.onSurfaceVariant)
            if (state.connected && state.totpRequired) {
                var code by remember { mutableStateOf("") }
                Text("Gib den Code aus deiner Authenticator-App oder einen Wiederherstellungscode ein.")
                FormTextField(code, { code = it.take(64) }, label = "Code", singleLine = true,
                    enabled = !state.busy, modifier = Modifier.fillMaxWidth())
                Button(onClick = { submitCode(code); code = "" }, modifier = Modifier.fillMaxWidth(),
                    enabled = !state.busy && code.isNotBlank()) { Text("Anmelden") }
                TextButton(onClick = cancelCode, enabled = !state.busy) { Text("Zurück zur Anmeldung") }
            } else if (state.connected) {
                FormTextField(username, { username = it }, label = "Benutzername", singleLine = true,
                    enabled = !state.busy, modifier = Modifier.fillMaxWidth())
                FormTextField(password, { password = it }, label = "Passwort", singleLine = true,
                    enabled = !state.busy, modifier = Modifier.fillMaxWidth(), visualTransformation = PasswordVisualTransformation(),
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password))
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Checkbox(rememberLogin, { rememberLogin = it }, enabled = !state.busy)
                    Text("Eingeloggt bleiben")
                }
                Button(onClick = { login(username, password, rememberLogin); password = "" }, modifier = Modifier.fillMaxWidth(),
                    enabled = !state.busy && username.isNotBlank() && password.isNotEmpty()) { Text("Anmelden") }
                TextButton(onClick = { openBrowser(context, state.server + "register") }, enabled = !state.busy) { Text("Konto im Browser anlegen") }
            } else {
                Text("Verbindung zum Server herstellen. Der Server muss die native App-API unterstützen.")
                Button(onClick = retry, enabled = !state.busy, modifier = Modifier.fillMaxWidth()) { Text("Erneut verbinden") }
            }
            TextButton(onClick = changeServer, enabled = !state.busy) { Text("Serveradresse ändern") }
            if (state.busy) LinearProgressIndicator(Modifier.fillMaxWidth())
        }
    }
}

@Composable private fun LibraryScreen(state: ViewerState, visible: List<Game>,
    sort: GameSort, changeSort: (GameSort) -> Unit, changeStatus: (Int, String) -> Unit,
    select: (Game) -> Unit) {
    Column(Modifier.fillMaxSize().padding(horizontal = 20.dp)) {
        Text("DEINE BIBLIOTHEK", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelSmall, letterSpacing = 2.sp)
        Row(Modifier.fillMaxWidth().padding(vertical = 8.dp), verticalAlignment = Alignment.CenterVertically) {
            Text("${visible.size} Titel", modifier = Modifier.weight(1f), style = MaterialTheme.typography.labelLarge)
            ChoiceField("Sortierung", sort.label, GameSort.entries.map { it.label }, modifier = Modifier.width(200.dp), compact = true) { label ->
                changeSort(GameSort.entries.first { it.label == label })
            }
        }
        state.genreMessage?.let { message ->
            Text(message, Modifier.padding(bottom = 8.dp), style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        if (visible.isEmpty()) Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
            Text(if (state.games.isEmpty()) "Deine Sammlung wartet auf das erste Spiel.\nTippe auf +, um einen Titel hinzuzufügen."
                else "Keine Spiele für diese Filter gefunden.", color = MaterialTheme.colorScheme.onSurfaceVariant)
        } else LazyVerticalGrid(columns = GridCells.Fixed(state.postersPerRow), horizontalArrangement = Arrangement.spacedBy(12.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp), contentPadding = PaddingValues(bottom = 90.dp)) {
            items(visible, key = { it.id }) { game ->
                GameCard(game, select, !state.busy, state.showCoverStatus, state.titleInsideCover, changeStatus)
            }
        }
    }
}

@Composable private fun SummaryCard(label: String, value: String, modifier: Modifier = Modifier) {
    Surface(modifier, shape = RoundedCornerShape(16.dp), color = MaterialTheme.colorScheme.surface) {
        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text(label, style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            Text(value, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
        }
    }
}

private fun statusIcon(status: String): ImageVector = when (status) {
    "Gespielt" -> Icons.Default.Check
    "Abgebrochen" -> NativeIcons.Block
    else -> Icons.Default.Close
}

@Composable private fun GameCard(game: Game, select: (Game) -> Unit, statusEnabled: Boolean, showCoverStatus: Boolean,
    titleInsideCover: Boolean, changeStatus: (Int, String) -> Unit) {
    // Round only the cover. Clipping the entire card also clips the lower text corners.
    Column(Modifier.clickable { select(game) }) {
        Box(Modifier.fillMaxWidth().aspectRatio(0.72f).clip(RoundedCornerShape(16.dp)).background(MaterialTheme.colorScheme.surfaceVariant)) {
            Icon(NativeIcons.Gamepad, null, Modifier.size(48.dp).align(Alignment.Center))
            GameCoverImage(game, "Cover von ${game.title}", Modifier.fillMaxSize())
            if (game.rating != null || titleInsideCover) {
                Column(Modifier.align(Alignment.BottomCenter).fillMaxWidth()
                    .background(Brush.verticalGradient(0f to Color.Transparent,
                        .4f to Color.Black.copy(alpha = .84f), 1f to Color.Black.copy(alpha = .96f)))
                    .padding(start = 10.dp, top = 20.dp, end = 10.dp, bottom = 10.dp),
                    verticalArrangement = Arrangement.spacedBy(3.dp)) {
                    if (game.rating != null) Text("★ ${game.rating}", color = Color.White,
                        modifier = Modifier.align(Alignment.End), fontSize = 13.sp)
                    if (titleInsideCover) Text(game.title, color = Color.White,
                        maxLines = 2, overflow = TextOverflow.Ellipsis, style = MaterialTheme.typography.titleSmall)
                }
            }
            if (showCoverStatus) Box(Modifier.padding(2.dp).align(Alignment.TopStart)) {
                var expanded by remember { mutableStateOf(false) }
                IconButton(onClick = { expanded = true }, enabled = statusEnabled,
                    modifier = Modifier.size(48.dp).semantics {
                        contentDescription = "Status von ${game.title} ändern: ${game.status}"
                    }) {
                    Box(Modifier.size(32.dp).clip(RoundedCornerShape(10.dp))
                        .background(Color.Black.copy(alpha = .85f)), contentAlignment = Alignment.Center) {
                        Icon(statusIcon(game.status), null, Modifier.size(18.dp), tint = Color.White)
                    }
                }
                DropdownMenu(expanded = expanded && statusEnabled, onDismissRequest = { expanded = false }) {
                    GAME_STATUSES.forEach { status ->
                        DropdownMenuItem(text = { Text(status) },
                            leadingIcon = { Icon(statusIcon(status), null) },
                            trailingIcon = { if (status == game.status) Icon(Icons.Default.Check, "Aktueller Status") },
                            onClick = {
                                expanded = false
                                if (status != game.status) changeStatus(game.id, status)
                            })
                    }
                }
            }
        }
        Column(Modifier.fillMaxWidth().padding(start = 4.dp, end = 4.dp, top = 8.dp, bottom = 4.dp),
            verticalArrangement = Arrangement.spacedBy(3.dp)) {
            if (!titleInsideCover) Text(game.title, maxLines = 2, overflow = TextOverflow.Ellipsis,
                style = MaterialTheme.typography.titleSmall)
            Text(game.ownedPlatforms.joinToString(" · ").ifEmpty { "Keine Besitzplattform" },
                maxLines = 2, overflow = TextOverflow.Ellipsis,
                color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.labelSmall)
            val copyCount = game.ownedCopies.size
            Text(if (copyCount == 1) "1 Exemplar" else "$copyCount Exemplare",
                color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.labelSmall)
        }
    }
}

@Composable internal fun ChoiceField(label: String, value: String, options: List<String>, modifier: Modifier = Modifier,
    enabled: Boolean = true, compact: Boolean = false, select: (String) -> Unit) {
    var expanded by remember { mutableStateOf(false) }
    Box(modifier) {
        OutlinedButton(onClick = { expanded = true }, enabled = enabled, shape = FormFieldShape,
            contentPadding = if (compact) PaddingValues(horizontal = 12.dp, vertical = 4.dp) else FormFieldPadding,
            modifier = Modifier.fillMaxWidth().then(if (compact) Modifier.semantics { contentDescription = label }
                else Modifier.heightIn(min = FormFieldMinHeight))) {
            if (compact) Text(value.ifEmpty { "Alle" }, modifier = Modifier.weight(1f), maxLines = 1,
                overflow = TextOverflow.Ellipsis, style = MaterialTheme.typography.bodyMedium)
            else Column(Modifier.weight(1f), horizontalAlignment = Alignment.Start) {
                    Text(label, style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    Text(value.ifEmpty { "Alle" }, maxLines = 1, overflow = TextOverflow.Ellipsis, style = MaterialTheme.typography.bodyMedium)
                }
            Icon(Icons.Default.KeyboardArrowDown, null, Modifier.size(20.dp))
        }
        DropdownMenu(expanded, { expanded = false }, modifier = Modifier.heightIn(max = 340.dp)) {
            options.forEach { item -> DropdownMenuItem(text = { Text(item.ifEmpty { "Alle" }) }, onClick = { select(item); expanded = false }) }
        }
    }
}

@Composable private fun FilterPanel(state: ViewerState, filter: CollectionFilter, matches: Int, change: (CollectionFilter) -> Unit, close: () -> Unit) {
    Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState()).padding(horizontal = 24.dp).padding(bottom = 24.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text("Deine Sammlung filtern", style = MaterialTheme.typography.headlineSmall)
        ChoiceField("Plattform", filter.platform, listOf("") + state.platforms) { change(filter.copy(platform = it)) }
        ChoiceField("Status", filter.status, listOf("") + GAME_STATUSES) { change(filter.copy(status = it)) }
        ChoiceField("Format", filter.format, listOf("", "Digital", "Physisch")) { change(filter.copy(format = it)) }
        ChoiceField("Engine", filter.engine, listOf("") + state.summary.engines) { change(filter.copy(engine = it)) }
        ChoiceField("Altersfreigabe", filter.ageRating, listOf("") + state.summary.ageRatings) { change(filter.copy(ageRating = it)) }
        ChoiceField("Min. Bewertung", filter.minimumRating?.toString().orEmpty(), listOf("") + (0..10).map { it.toString() }) { change(filter.copy(minimumRating = it.toIntOrNull())) }
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
            TextButton(onClick = { change(CollectionFilter(query = filter.query)) }) { Text("Zurücksetzen") }
            Button(onClick = close) { Text("$matches Titel anzeigen") }
        }
    }
}

@Composable private fun StatisticsScreen(summary: CollectionSummary) {
    LazyColumn(Modifier.fillMaxSize().padding(horizontal = 20.dp), verticalArrangement = Arrangement.spacedBy(12.dp), contentPadding = PaddingValues(bottom = 24.dp)) {
        item { Text("Deine Sammlung in Zahlen", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold) }
        item {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                SummaryCard("Spiele", summary.count.toString(), Modifier.weight(1f))
                SummaryCard("Ø Bewertung", summary.averageRating?.let { String.format(Locale.GERMAN, "%.1f", it) } ?: "–", Modifier.weight(1f))
                SummaryCard("Plattformen", summary.platformCount.toString(), Modifier.weight(1f))
            }
        }
        summary.distributions.forEach { distribution ->
            item(key = "heading:${distribution.title}") {
                Text(distribution.title, style = MaterialTheme.typography.titleMedium, modifier = Modifier.padding(top = 12.dp))
                if (distribution.total == 0) Text("Noch keine Daten", color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            items(distribution.rows, key = { "${distribution.title}:${it.first}" }) { (label, count) ->
                DistributionRow(label, count, distribution.total)
            }
        }
    }
}

@Composable private fun DistributionRow(label: String, count: Int, total: Int) {
    Surface(shape = RoundedCornerShape(16.dp), color = MaterialTheme.colorScheme.surface) {
        Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                Text(label, Modifier.weight(1f), style = MaterialTheme.typography.bodySmall)
                Text("$count (${count.toLong() * 100 / total} %)", style = MaterialTheme.typography.labelSmall)
            }
            LinearProgressIndicator(progress = { count.toFloat() / total }, modifier = Modifier.fillMaxWidth().height(7.dp).clip(CircleShape))
        }
    }
}

@Composable private fun ProfileScreen(state: ViewerState, incomingFriends: Int, settings: () -> Unit, friends: () -> Unit,
    logout: () -> Unit, editAvatar: () -> Unit) {
    val context = LocalContext.current
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(24.dp), verticalArrangement = Arrangement.spacedBy(18.dp)) {
        if (state.local) {
            Text("Profil", style = MaterialTheme.typography.headlineLarge, fontWeight = FontWeight.Bold)
            Text("Deine lokale Sammlung", color = MaterialTheme.colorScheme.onSurfaceVariant)
            OutlinedCard(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(16.dp)) {
                ProfileAction("Einstellungen", Icons.Default.Settings, true, onClick = settings)
            }
            return@Column
        }
        ProfileAvatarImage(state.username.orEmpty(), state.avatar.url, Modifier.size(64.dp))
        Text(state.username.orEmpty(), style = MaterialTheme.typography.headlineLarge, fontWeight = FontWeight.Bold)
        Text("Dein Profil", color = MaterialTheme.colorScheme.onSurfaceVariant)
        if (state.avatarPresets.isNotEmpty()) {
            OutlinedButton(onClick = editAvatar, enabled = !state.busy) { Text("Profilbild ändern") }
        }
        HorizontalDivider()
        Text("Server", style = MaterialTheme.typography.titleMedium)
        Text(state.server, color = MaterialTheme.colorScheme.onSurfaceVariant)
        OutlinedCard(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(16.dp)) {
            val friendsLabel = if (incomingFriends > 0) "Freunde und Anfragen ($incomingFriends)" else "Freunde und Anfragen"
            ProfileAction(friendsLabel, Icons.Default.Person, !state.busy, onClick = friends)
            HorizontalDivider(Modifier.padding(start = 52.dp, end = 16.dp))
            ProfileAction("Einstellungen", Icons.Default.Settings, true, onClick = settings)
            HorizontalDivider(Modifier.padding(start = 52.dp, end = 16.dp))
            ProfileAction("Konto im Browser verwalten", Icons.Default.AccountCircle, !state.busy,
                onClick = { openBrowser(context, state.server) })
            HorizontalDivider(Modifier.padding(start = 52.dp, end = 16.dp))
            ProfileAction("Abmelden", Icons.AutoMirrored.Filled.ExitToApp, !state.busy, emphasize = true, onClick = logout)
        }
    }
}

@Composable private fun GameDefaultsSettings(state: ViewerState, save: (GameDefaults) -> Unit) {
    var encoded by rememberSaveable(state.server, state.username, state.gameDefaults) {
        mutableStateOf(state.gameDefaults.json().toString())
    }
    val draft = GameDefaults.fromJson(JSONObject(encoded))
    fun change(value: GameDefaults) { encoded = value.json().toString() }
    var platformsOpen by rememberSaveable { mutableStateOf(false) }
    val enabled = !state.busy && (state.localReady || (state.connected && state.supportsGameDefaults))
    Text("Standardwerte für neue Spiele", style = MaterialTheme.typography.titleMedium)
    Text(if (state.local) "Für neue Spiele auf diesem Gerät." else "Für dein Konto in Web und Android. Beim Hinzufügen individuell änderbar.",
        style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
    ChoiceField("Titeltyp bei der Suche", draft.gameType.label, IgdbGameType.entries.map { it.label }, enabled = enabled) { label ->
        change(draft.copy(gameType = IgdbGameType.entries.first { it.label == label }))
    }
    ChoiceField("Format", draft.format, listOf("Digital", "Physisch"), enabled = enabled) { change(draft.copy(format = it)) }
    ChoiceField("Status", draft.status, GAME_STATUSES, enabled = enabled) { change(draft.copy(status = it)) }
    OutlinedButton(onClick = { platformsOpen = true }, enabled = enabled, modifier = Modifier.fillMaxWidth()) {
        Text(if (draft.platforms.isEmpty()) "Besitzplattformen wählen" else draft.platforms.joinToString(", "))
    }
    Button(onClick = { save(draft) }, enabled = enabled) { Text("Standardwerte speichern") }
    state.defaultsMessage?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
    state.error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
    if (!state.local && (!state.connected || !state.supportsGameDefaults)) Text("Zum Ändern mit einem aktuellen Server verbinden. Gespeicherte Standardwerte gelten auch offline.",
        style = MaterialTheme.typography.bodySmall)
    if (platformsOpen) AlertDialog(onDismissRequest = { platformsOpen = false }, title = { Text("Besitzplattformen") }, text = {
        LazyColumn(Modifier.heightIn(max = 420.dp)) {
            items(state.platforms) { platform ->
                Row(Modifier.fillMaxWidth().clickable(enabled = enabled) {
                    change(draft.copy(platforms = if (platform in draft.platforms) draft.platforms - platform else draft.platforms + platform))
                }, verticalAlignment = Alignment.CenterVertically) {
                    Checkbox(platform in draft.platforms, null)
                    Text(platform, modifier = Modifier.padding(vertical = 12.dp))
                }
            }
        }
    }, confirmButton = { TextButton(onClick = { platformsOpen = false }) { Text("Übernehmen") } })
}

@Composable private fun SettingsDialog(model: CollectionViewModel, state: ViewerState, setTheme: (String) -> Unit,
    setPostersPerRow: (Int) -> Unit, setShowCoverStatus: (Boolean) -> Unit, setTitleInsideCover: (Boolean) -> Unit,
    saveDefaults: (GameDefaults) -> Unit,
    server: () -> Unit, steam: () -> Unit, playStation: () -> Unit, security: () -> Unit, igdb: () -> Unit, close: () -> Unit) {
    var infoOpen by rememberSaveable { mutableStateOf(false) }
    FullScreenDialog("Einstellungen", true, close) {
        Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(24.dp),
            verticalArrangement = Arrangement.spacedBy(18.dp)) {
            GameDefaultsSettings(state, saveDefaults)
            HorizontalDivider()
            Text("Darstellung auf diesem Gerät", style = MaterialTheme.typography.titleMedium)
            listOf("cinematic" to "Cinematic Dark", "editorial" to "Editorial Shelf").forEach { (key, label) ->
                Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(12.dp)).clickable { setTheme(key) },
                    verticalAlignment = Alignment.CenterVertically) {
                    RadioButton(state.theme == key, { setTheme(key) })
                    Text(label)
                }
            }
            val belowCover = "Unter dem Cover"
            val insideCover = "Im Cover"
            ChoiceField("Spieltitel in der Sammlung", if (state.titleInsideCover) insideCover else belowCover,
                listOf(belowCover, insideCover)) { setTitleInsideCover(it == insideCover) }
            HorizontalDivider()
            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                Column(Modifier.weight(1f).padding(end = 12.dp)) {
                    Text("Statusauswahl auf Covern", style = MaterialTheme.typography.titleSmall)
                    Text("Status direkt in der Sammlung ändern", style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
                Switch(checked = state.showCoverStatus, onCheckedChange = setShowCoverStatus,
                    modifier = Modifier.semantics { contentDescription = "Statusauswahl auf Covern" })
            }
            Text("Poster pro Reihe", style = MaterialTheme.typography.titleMedium)
            Text("Wähle, wie viele Titel nebeneinander angezeigt werden. Die Postergröße passt sich an die Bildschirmbreite an.",
                style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            ChoiceField("Anzahl pro Reihe", state.postersPerRow.toString(), (1..3).map { it.toString() }) {
                setPostersPerRow(it.toInt())
            }
            TextButton(onClick = { setPostersPerRow(2) }) { Text("Standard wiederherstellen (2 pro Reihe)") }
            HorizontalDivider()
            if (state.local) {
                OutlinedCard(Modifier.fillMaxWidth(), shape = RoundedCornerShape(16.dp)) {
                    ProfileAction("IGDB-Zugang", Icons.Default.Search, !state.busy, onClick = igdb)
                }
                Text(state.igdbStatus, style = MaterialTheme.typography.bodySmall)
                LocalBackupActions(model)
                OutlinedCard(Modifier.fillMaxWidth(), shape = RoundedCornerShape(16.dp)) {
                    ProfileAction("Info", Icons.Default.Info, true, onClick = { infoOpen = true })
                }
                return@Column
            }
            Text("Server", style = MaterialTheme.typography.titleMedium)
            Text(state.server, color = MaterialTheme.colorScheme.onSurfaceVariant)
            OutlinedCard(Modifier.fillMaxWidth(), shape = RoundedCornerShape(16.dp)) {
                ProfileAction("Serveradresse ändern", Icons.Default.Settings, !state.busy, onClick = server)
            }
            val steamHint = when {
                !state.connected -> "Verbinde dich mit dem Server, um Steam zu nutzen."
                state.steamImportOffered == false -> "Der Steam-Web-API-Schlüssel fehlt in der Serverkonfiguration."
                state.steamImportOffered == null -> "Dieser Server meldet keine Unterstützung für den Steam-Import."
                else -> null
            }
            ImportSettingsCard("Steam", steamHint, !state.busy, steam)
            val playStationHint = when {
                !state.connected -> "Verbinde dich mit dem Server, um PlayStation zu nutzen."
                state.supportsPlayStation -> null
                state.playStationImportBlocker == "configuration" -> "Die PlayStation-Anbindung ist auf diesem Server noch nicht eingerichtet."
                state.playStationImportBlocker == "connection" && state.server.startsWith("https://") ->
                    "Der Server erkennt die HTTPS-Verbindung nicht. Prüfe die Konfiguration des Reverse-Proxys und der sicheren Sitzungscookies."
                state.playStationImportBlocker == "connection" -> "Öffne Games Collection über HTTPS, um PlayStation zu nutzen."
                state.server.startsWith("https://") -> "Der Server hat PlayStation nicht freigegeben. Prüfe die PlayStation- und HTTPS-Proxy-Konfiguration."
                else -> "Für PlayStation braucht der Server eine eingerichtete Anbindung und eine HTTPS-Verbindung."
            }
            ImportSettingsCard("PlayStation", playStationHint, !state.busy, playStation)
            OutlinedCard(Modifier.fillMaxWidth(), shape = RoundedCornerShape(16.dp)) {
                ProfileAction("Sicherheit", Icons.Default.Lock, !state.busy, onClick = security)
                HorizontalDivider(Modifier.padding(start = 52.dp, end = 16.dp))
                ProfileAction("Info", Icons.Default.Info, true, onClick = { infoOpen = true })
            }
        }
    }
    if (infoOpen) InfoDialog(state.server, state.privacyEnabled, state.imprintEnabled) { infoOpen = false }
}

@Composable private fun ImportSettingsCard(label: String, hint: String?, enabled: Boolean, open: () -> Unit) {
    OutlinedCard(Modifier.fillMaxWidth(), shape = RoundedCornerShape(16.dp)) {
        ProfileAction(label, NativeIcons.Library, enabled && hint == null, onClick = open)
        if (hint != null) {
            Text(hint, modifier = Modifier.padding(start = 16.dp, end = 16.dp, bottom = 12.dp),
                style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}

@Composable private fun InfoDialog(
    server: String, privacyEnabled: Boolean, imprintEnabled: Boolean, close: () -> Unit
) {
    val context = LocalContext.current
    FullScreenDialog("Info", true, close) {
        Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(24.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                BrandIcon(48.dp)
                Column {
                    Text("Games Collection", style = MaterialTheme.typography.titleLarge)
                    Text("Android-Version ${BuildConfig.VERSION_NAME}", color = MaterialTheme.colorScheme.onSurfaceVariant,
                        style = MaterialTheme.typography.bodySmall)
                }
            }
            HorizontalDivider()
            Metadata("Entwickler", "Mehmet Bennavi (mehmet-b-90)")
            OutlinedCard(Modifier.fillMaxWidth(), shape = RoundedCornerShape(16.dp)) {
                ProfileAction("GitHub\ngithub.com/mehmet-b-90/games_collection", Icons.Default.Info, true,
                    onClick = { openBrowser(context, "https://github.com/mehmet-b-90/games_collection") })
            }
            Metadata("Lizenz", "Für das Projekt ist keine Lizenz angegeben.")
            if (privacyEnabled) OutlinedCard(Modifier.fillMaxWidth(), shape = RoundedCornerShape(16.dp)) {
                ProfileAction("Datenschutzerklärung", Icons.Default.Info, true,
                    onClick = { openBrowser(context, server.trimEnd('/') + "/datenschutz") })
            }
            if (imprintEnabled) OutlinedCard(Modifier.fillMaxWidth(), shape = RoundedCornerShape(16.dp)) {
                ProfileAction("Impressum", Icons.Default.Info, true,
                    onClick = { openBrowser(context, server.trimEnd('/') + "/impressum") })
            }
            OutlinedCard(Modifier.fillMaxWidth(), shape = RoundedCornerShape(16.dp)) {
                ProfileAction("IGDB\nSpieldaten und Standardcover", Icons.Default.Search, true,
                    onClick = { openBrowser(context, "https://www.igdb.com/") })
            }
        }
    }
}

@Composable private fun ProfileAction(label: String, icon: ImageVector, enabled: Boolean,
    emphasize: Boolean = false, onClick: () -> Unit) {
    val color = when {
        !enabled -> MaterialTheme.colorScheme.onSurface.copy(alpha = .38f)
        emphasize -> MaterialTheme.colorScheme.error
        else -> MaterialTheme.colorScheme.onSurface
    }
    Row(Modifier.fillMaxWidth().heightIn(min = 48.dp).clickable(enabled = enabled, role = Role.Button, onClick = onClick)
        .padding(horizontal = 16.dp, vertical = 12.dp), verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(12.dp)) {
        Icon(icon, null, tint = color, modifier = Modifier.size(24.dp))
        Text(label, color = color, modifier = Modifier.weight(1f), style = MaterialTheme.typography.bodyMedium)
        if (!emphasize) Icon(Icons.AutoMirrored.Filled.ArrowForward, null, tint = color, modifier = Modifier.size(18.dp))
    }
}

@Composable private fun SearchDialog(wishlist: Wishlist, state: ViewerState, results: List<Game>, search: (String, String, IgdbGameType) -> Unit,
    close: () -> Unit, select: (Game) -> Unit, linkTitle: String? = null, configureIgdb: () -> Unit) {
    var query by rememberSaveable { mutableStateOf(linkTitle.orEmpty()) }
    var year by rememberSaveable { mutableStateOf("") }
    var gameType by rememberSaveable { mutableStateOf(if (linkTitle == null) state.gameDefaults.gameType else IgdbGameType.ALL) }
    var searched by rememberSaveable { mutableStateOf(false) }
    FullScreenDialog(if (linkTitle == null) "Spiel hinzufügen" else "IGDB-Titel zuordnen", !state.busy, close) {
        LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(start = 20.dp, end = 20.dp, bottom = 12.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)) {
            item {
                Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    Text("Suche nach einem Titel in IGDB.", color = MaterialTheme.colorScheme.onSurfaceVariant)
                    FormTextField(query, { query = it }, label = "Spieletitel", singleLine = true,
                        enabled = !state.busy, modifier = Modifier.fillMaxWidth())
                    FormTextField(year, { year = it.filter(Char::isDigit).take(4) }, label = "Release-Jahr (optional)", singleLine = true,
                        enabled = !state.busy, keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number), modifier = Modifier.fillMaxWidth())
                    ChoiceField("Titeltyp", gameType.label, IgdbGameType.entries.map { it.label },
                        modifier = Modifier.fillMaxWidth(), enabled = !state.busy) { label ->
                        gameType = IgdbGameType.entries.first { it.label == label }
                    }
                    Button(onClick = { searched = true; search(query, year, gameType) }, enabled = !state.busy && query.isNotBlank(), modifier = Modifier.fillMaxWidth()) {
                        Icon(Icons.Default.Search, null); Spacer(Modifier.width(8.dp)); Text("IGDB durchsuchen")
                    }
                    Text(state.igdbStatus, style = MaterialTheme.typography.bodySmall)
                    if (state.local) TextButton(onClick = configureIgdb, enabled = !state.busy) { Text("IGDB-Zugang verwalten") }
                    if (state.busy) LinearProgressIndicator(Modifier.fillMaxWidth())
                }
            }
            if (searched && results.isEmpty() && !state.busy && state.error == null) {
                item {
                    Text(if (linkTitle == null) "Keine Treffer. Ändere die Suche oder lege den Titel manuell an."
                        else "Keine Treffer. Ändere die Suche oder gib die IGDB-ID ein.")
                }
            }
            if (linkTitle == null) {
                item {
                    TextButton(onClick = { select(Game(title = query.trim())) }, enabled = !state.busy) { Text("Spiel manuell anlegen") }
                }
            }
            items(results, key = { it.igdbId ?: it.title }) { game ->
                Surface(shape = RoundedCornerShape(16.dp), color = MaterialTheme.colorScheme.surfaceVariant,
                    modifier = Modifier.fillMaxWidth().clickable(enabled = !state.busy) { select(game) }) {
                    Row(Modifier.padding(10.dp), verticalAlignment = Alignment.CenterVertically) {
                        GameCoverImage(game, null, Modifier.size(48.dp, 66.dp).clip(RoundedCornerShape(8.dp)))
                        Column(Modifier.padding(start = 14.dp).weight(1f)) {
                            Text(game.title, fontWeight = FontWeight.Bold)
                            Text(game.release, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            if (linkTitle == null) WishButton(game, wishlist)
                        }
                    }
                }
            }
        }
    }
}

@Composable internal fun FullScreenDialog(title: String, dismissible: Boolean, close: () -> Unit, content: @Composable () -> Unit) {
    Dialog(onDismissRequest = close, properties = DialogProperties(dismissOnBackPress = dismissible,
        dismissOnClickOutside = false, usePlatformDefaultWidth = false, decorFitsSystemWindows = false)) {
        val window = (LocalView.current.parent as? DialogWindowProvider)?.window
        val lightBars = MaterialTheme.colorScheme.background.luminance() > 0.5f
        LaunchedEffect(window, lightBars) {
            if (window != null) WindowCompat.getInsetsController(window, window.decorView).apply {
                isAppearanceLightStatusBars = lightBars
                isAppearanceLightNavigationBars = lightBars
            }
        }
        Scaffold(modifier = Modifier.fillMaxSize(), containerColor = MaterialTheme.colorScheme.background,
            contentWindowInsets = WindowInsets.safeDrawing, topBar = {
                TopAppBar(title = { Text(title, maxLines = 1, overflow = TextOverflow.Ellipsis) }, navigationIcon = {
                    IconButton(onClick = close, enabled = dismissible) { Icon(Icons.AutoMirrored.Filled.ArrowBack, "Zurück") }
                }, windowInsets = WindowInsets.systemBarsAndCutout.only(WindowInsetsSides.Top + WindowInsetsSides.Horizontal))
            }) { padding ->
            Box(Modifier.padding(padding).consumeWindowInsets(padding).fillMaxSize()) { content() }
        }
    }
}

@Composable private fun GameDialog(game: Game, state: ViewerState, edit: Boolean, pending: Boolean, startEditing: () -> Unit,
    close: () -> Unit, changeDraft: (Game) -> Unit, pickCover: (Uri) -> Unit, save: (Game) -> Unit, delete: () -> Unit,
    retry: () -> Unit, collectionPage: CollectionDetailPage?, browse: (Int) -> Unit, saveCopies: (Game, () -> Unit) -> Unit,
    metadataClient: ApiClient?, cacheAddons: (Int, Int, ApiClient, List<GameAddon>) -> Unit,
    localMetadata: CollectionViewModel?, searchForLink: () -> Unit) {
    val context = LocalContext.current
    val coverPicker = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri ->
        uri?.let(pickCover)
    }
    var copyIndex by rememberSaveable(game.id) { mutableStateOf<Int?>(null) }
    var removingCopy by rememberSaveable(game.id) { mutableStateOf<Int?>(null) }
    val copyWriteBlocked = state.queue.any { it.localId == game.id && it.attempted }
    fun updateCopies(copies: List<GameCopy>, catalog: List<GameAddon>? = game.igdbAddons) {
        val changed = game.withCopies(copies).copy(igdbAddons = catalog)
        val closeCopy = { copyIndex = null; removingCopy = null }
        if (edit) { changeDraft(changed); closeCopy() }
        else saveCopies(changed, closeCopy)
    }
    var confirmDelete by rememberSaveable { mutableStateOf(false) }
    var hours by rememberSaveable(state.server, state.username, game.id, game.playtimeMinutes, edit) {
        mutableStateOf(game.playtimeMinutes?.div(60)?.toString().orEmpty())
    }
    var minutes by rememberSaveable(state.server, state.username, game.id, game.playtimeMinutes, edit) {
        mutableStateOf(game.playtimeMinutes?.rem(60)?.toString().orEmpty())
    }
    val invalidMinutes = (minutes.toIntOrNull() ?: 0) > 59
    val enteredPlaytime = if (hours.isEmpty() && minutes.isEmpty()) null
        else (hours.toIntOrNull() ?: 0) * 60 + (minutes.toIntOrNull() ?: 0)
    val igdbId = game.igdbId?.takeIf { it > 0 }
    val localIgdbRevision = localMetadata?.localIgdbRevision
    val igdbPlaytime = key(igdbId, metadataClient, game.igdbPlaytime, localIgdbRevision) {
        produceState<Result<IgdbDurations>?>(null) {
            if (game.igdbPlaytime == null && igdbId != null) {
                if (localMetadata != null) {
                    value = localMetadata.localDurations(igdbId)
                    value?.getOrNull()?.let { localMetadata.cacheLocalMetadata(game.id, igdbId, durations = it) }
                } else if (metadataClient != null) value = loadIgdbPlaytime(metadataClient, igdbId)
            }
        }.value
    }
    val editorEnabled = !state.busy && !pending && !copyWriteBlocked
    val valid = game.title.isNotBlank() && game.title.length <= 200 && game.ownedCopies.size <= 100
            && (game.release.isEmpty() || (game.release.length == 4 && game.release.toIntOrNull() in 1900..2100))
    val content: @Composable (Game, Boolean) -> Unit = { draft, active ->
        val editable = active && editorEnabled
        val scroll = key(draft.id) { rememberLazyListState() }
        LazyColumn(Modifier.fillMaxSize().padding(horizontal = 20.dp), state = scroll,
            verticalArrangement = Arrangement.spacedBy(16.dp),
            contentPadding = PaddingValues(top = if (collectionPage == null) 0.dp else 20.dp, bottom = 24.dp)) {
            item {
                Row(horizontalArrangement = Arrangement.spacedBy(if (collectionPage == null) 20.dp else 14.dp)) {
                    Box(Modifier.width(if (collectionPage == null) 112.dp else 96.dp).aspectRatio(.72f).clip(RoundedCornerShape(16.dp))
                        .background(MaterialTheme.colorScheme.surfaceVariant), contentAlignment = Alignment.Center) {
                        Icon(NativeIcons.Gamepad, null)
                        GameCoverImage(draft, "Cover von ${draft.title}", Modifier.fillMaxSize())
                    }
                    Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                        Text(draft.title.ifEmpty { "Dein neues Spiel" }, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
                        Text(listOf(draft.release, draft.ageRating).filter { it.isNotBlank() }.joinToString(" · "), color = MaterialTheme.colorScheme.onSurfaceVariant)
                        if (edit) {
                            OutlinedButton(onClick = {
                                coverPicker.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly))
                            }, enabled = editable) { Text("Cover wählen") }
                            if (draft.customCoverEdit?.isNotEmpty() ?: draft.customCoverUrl.isNotEmpty()) {
                                TextButton(onClick = {
                                    changeDraft(draft.copy(customCoverEdit = if (draft.customCoverUrl.isEmpty()) null else ""))
                                }, enabled = editable) { Text("Standardcover") }
                            }
                        } else Text(draft.status + (draft.rating?.let { " · ★ $it/10" } ?: ""))
                    }
                }
            }
            if (pending && !state.busy) item {
                Text("Der Ausgang der Änderung ist unklar. Prüfe denselben Vorgang erneut, bevor du den Entwurf änderst.")
                Button(onClick = retry, modifier = Modifier.fillMaxWidth()) { Text("Vorgang erneut prüfen") }
            }
            item { GameMetadata(draft) }
            val currentGame = draft.id == game.id
            val estimates = draft.igdbPlaytime ?: igdbPlaytime?.getOrNull().takeIf { currentGame }
            if (estimates != null || (currentGame && igdbId != null && (metadataClient != null || localMetadata != null))) item {
                IgdbPlaytime(estimates, loading = estimates == null && igdbPlaytime == null)
            }
            if (!edit && draft.status == PLAYED_STATUS && draft.playtimeMinutes != null) item {
                Metadata("Eigene Spielzeit", formatPlaytime(draft.playtimeMinutes.toLong()))
            }
            item {
                GameCopiesList(draft, editable,
                    add = { copyIndex = -1 }, edit = { copyIndex = it }, remove = { removingCopy = it })
            }
            if (edit && draft.igdbId == null) item {
                TextButton(onClick = searchForLink, enabled = editable) { Text("IGDB-Titel zuordnen") }
            }
            if (!edit && draft.playStation.any { it.platform in draft.ownedPlatforms }) item {
                PlayStationGameDetails(draft, metadataClient)
            }
            if (edit) {
                item { FormTextField(draft.title, { changeDraft(draft.copy(title = it)) }, label = "Spieletitel", singleLine = false,
                    enabled = editable, modifier = Modifier.fillMaxWidth()) }
                item { FormTextField(draft.release, { changeDraft(draft.copy(release = it.filter(Char::isDigit).take(4))) }, label = "Release-Jahr",
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number), enabled = editable, modifier = Modifier.fillMaxWidth()) }
                item { ChoiceField("Status", draft.status, GAME_STATUSES, enabled = editable) { changeDraft(draft.copy(status = it)) } }
                item { ChoiceField("Bewertung", draft.rating?.toString() ?: "Nicht bewertet", listOf("Nicht bewertet") + (0..10).map { it.toString() }, enabled = editable) { changeDraft(draft.copy(rating = it.toIntOrNull())) } }
                if (draft.status == PLAYED_STATUS) item {
                    PersonalPlaytimeFields(hours, minutes, { hours = it }, { minutes = it }, invalidMinutes, editable)
                }
            } else {
                item { Button(onClick = startEditing, enabled = editable, modifier = Modifier.fillMaxWidth()) { Icon(Icons.Default.Edit, null); Spacer(Modifier.width(8.dp)); Text("Bearbeiten") } }
            }
            if (draft.igdbUrl.isNotEmpty()) item { OutlinedButton(enabled = active, onClick = { openBrowser(context, draft.igdbUrl) }, modifier = Modifier.fillMaxWidth()) { Text("Zu IGDB") } }
            if (draft.title.isNotBlank()) item {
                OutlinedButton(enabled = active, onClick = { openBrowser(context, "https://www.dekudeals.com/search?q=${Uri.encode(draft.title)}") }, modifier = Modifier.fillMaxWidth()) { Text("Zu Deku Deals") }
            }
            if (draft.id != 0) item { TextButton(onClick = { confirmDelete = true }, enabled = editable) { Text("Spiel löschen", color = MaterialTheme.colorScheme.error) } }
            if (state.busy && !edit) item { LinearProgressIndicator(Modifier.fillMaxWidth()) }
        }
    }
    FullScreenDialog(if (edit) if (game.id == 0) "Neues Spiel" else "Spiel bearbeiten" else "Spieldetails", !state.busy, close) {
        if (collectionPage != null) {
            key(collectionPage.previous?.id, game.id, collectionPage.next?.id) {
                CollectionDetailsPager(collectionPage, game, !state.busy && !confirmDelete && copyIndex == null && removingCopy == null, browse, content)
            }
        } else if (edit) {
            Column(Modifier.fillMaxSize()) {
                Box(Modifier.weight(1f)) { content(game, true) }
                if (state.busy) LinearProgressIndicator(Modifier.fillMaxWidth()) else HorizontalDivider()
                Row(Modifier.fillMaxWidth().padding(horizontal = 20.dp, vertical = 8.dp),
                    horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedButton(onClick = close, enabled = !state.busy, modifier = Modifier.weight(1f)) {
                        Text("Abbrechen")
                    }
                    Button(onClick = {
                        val updated = if (game.status == PLAYED_STATUS && enteredPlaytime != game.playtimeMinutes) {
                            game.copy(playtimeMinutes = enteredPlaytime, playtimeEdited = true)
                        } else game
                        save(updated.copy(title = updated.title.trim(),
                            igdbPlaytime = updated.igdbPlaytime ?: igdbPlaytime?.getOrNull().takeIf { state.local }))
                    }, enabled = valid && editorEnabled && (game.status != PLAYED_STATUS || !invalidMinutes),
                        modifier = Modifier.weight(1f)) {
                        Text(if (state.connected || state.local) "Speichern" else "Lokal speichern")
                    }
                }
            }
        } else content(game, true)
    }
    val editable = editorEnabled
    copyIndex?.let { index ->
        key(game.id, index) {
            val original = game.ownedCopies.getOrNull(index)
            val addonClient = metadataClient?.takeIf { it.supportsCopyAddons }
            var addonRetry by remember { mutableIntStateOf(0) }
            val addonResult = key(igdbId, addonClient, addonRetry, localIgdbRevision) {
                produceState<Result<List<GameAddon>>?>(null) {
                    if (igdbId != null && addonClient != null) {
                        val result = loadGameAddons(addonClient, igdbId)
                        result.getOrNull()?.let { cacheAddons(game.id, igdbId, addonClient, it) }
                        value = result
                    } else if (igdbId != null && localMetadata != null && (game.igdbAddons == null || addonRetry > 0)) {
                        val result = localMetadata.localAddons(igdbId)
                        result.getOrNull()?.let { localMetadata.cacheLocalMetadata(game.id, igdbId, addons = it) }
                        value = result
                    }
                }.value
            }
            val stored = state.games.firstOrNull { it.id == game.id && it.igdbId == igdbId }?.igdbAddons
            val cached = stored?.let { addonOptions(it, game.igdbAddons, game.addonIdsForCatalog) } ?: game.igdbAddons
            val catalog = addonResult?.getOrNull()?.let { addonOptions(it, cached, game.addonIdsForCatalog) } ?: cached
            val message = when {
                igdbId == null -> "Ordne dem Spiel im Spieleditor einen IGDB-Titel zu, um DLCs auszuwählen."
                state.connected && addonClient == null -> "Aktualisiere den Server, um DLCs je Exemplar zu bearbeiten."
                state.local && catalog == null && addonResult?.isFailure == true ->
                    (addonResult.exceptionOrNull() as? IgdbException)?.message ?: "DLCs und Erweiterungen konnten nicht geladen werden."
                state.local && catalog != null -> null
                state.local -> "DLCs und Erweiterungen werden geladen …"
                addonResult?.isFailure == true -> (addonResult.exceptionOrNull() as? ApiException)?.message
                    ?: "DLCs und Erweiterungen konnten nicht geladen werden."
                catalog == null && !state.connected -> "Verbinde dich mit dem Server, um die DLC-Liste zu laden."
                catalog == null -> "DLCs und Erweiterungen werden geladen …"
                else -> null
            }
            val canSelect = igdbId != null && (addonClient != null || !state.connected)
            val options = CopyDlcOptions(catalog.orEmpty(), original?.let(game::addonsForCopy).orEmpty(),
                if (canSelect) game.offeredAddonIds(index) else emptySet(),
                state.local || addonClient != null || game.unassignedAddonIds != null, canSelect, message,
                if (addonResult?.isFailure == true) ({ addonRetry += 1 }) else null)
            GameCopyEditor(game.title, original, state.platforms,
                state.gameDefaults.format, editable, edit, dismissible = !state.busy, addons = options,
                close = { copyIndex = null }, save = { value ->
                    val copies = game.ownedCopies.toMutableList()
                    if (index < 0) copies.add(value) else copies[index] = value
                    updateCopies(copies, catalog)
                })
        }
    }
    removingCopy?.let { index ->
        AlertDialog(onDismissRequest = { if (!state.busy) removingCopy = null }, title = { Text("Exemplar entfernen?") },
            text = { Text(if (game.ownedCopies.getOrNull(index)?.let(game::addonsForCopy).orEmpty().isNotEmpty())
                "Dieses Exemplar und seine DLC-Auswahl werden entfernt." else "Der Spieleintrag mit Bewertung und Status bleibt erhalten.") },
            confirmButton = { TextButton(enabled = editable, onClick = {
                updateCopies(game.ownedCopies.filterIndexed { position, _ -> position != index })
            }) { Text("Entfernen") } },
            dismissButton = { TextButton(enabled = !state.busy, onClick = { removingCopy = null }) { Text("Abbrechen") } })
    }
    if (confirmDelete) AlertDialog(onDismissRequest = { confirmDelete = false }, title = { Text("Spiel löschen?") },
        text = { Text("„${game.title}“ wird aus deiner Sammlung gelöscht.") }, confirmButton = {
            TextButton(onClick = { confirmDelete = false; delete() }) { Text("Löschen", color = MaterialTheme.colorScheme.error) }
        }, dismissButton = { TextButton(onClick = { confirmDelete = false }) { Text("Abbrechen") } })
}

@Composable private fun CollectionDetailsPager(page: CollectionDetailPage, game: Game, enabled: Boolean,
    browse: (Int) -> Unit, content: @Composable (Game, Boolean) -> Unit) {
    val (previous, next, position, total) = page
    val games = listOfNotNull(previous, game, next)
    val initialPage = if (previous == null) 0 else 1
    val pager = rememberPagerState(initialPage = initialPage, pageCount = { games.size })
    val scope = rememberCoroutineScope()
    val settledGame = games.getOrNull(pager.settledPage)
    // Keep the editor target on the current game until the pager has snapped into place.
    LaunchedEffect(settledGame?.id, enabled) {
        if (enabled && settledGame != null && settledGame.id != game.id) browse(settledGame.id)
    }
    val idle = enabled && !pager.isScrollInProgress && pager.settledPage == initialPage
    Column(Modifier.fillMaxSize()) {
        HorizontalPager(
            state = pager,
            modifier = Modifier.weight(1f),
            contentPadding = PaddingValues(horizontal = 28.dp, vertical = 6.dp),
            pageSpacing = 12.dp,
            beyondViewportPageCount = 1,
            flingBehavior = PagerDefaults.flingBehavior(state = pager, snapPositionalThreshold = 0.2f),
            userScrollEnabled = enabled && games.size > 1,
            key = { games[it].id }
        ) { index ->
            val selected = index == initialPage
            Surface(
                modifier = Modifier.fillMaxSize().then(
                    if (selected) Modifier else Modifier.semantics { hideFromAccessibility() }
                ),
                shape = RoundedCornerShape(22.dp),
                color = MaterialTheme.colorScheme.surface,
                border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant)
            ) {
                content(games[index], idle && selected)
            }
        }
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.Center,
            verticalAlignment = Alignment.CenterVertically) {
            IconButton(
                onClick = { scope.launch { pager.animateScrollToPage(initialPage - 1) } },
                enabled = idle && previous != null
            ) { Icon(Icons.AutoMirrored.Filled.ArrowBack, "Vorheriger Titel") }
            Text("$position / $total", style = MaterialTheme.typography.labelMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(horizontal = 10.dp).semantics { contentDescription = "Titel $position von $total" })
            IconButton(
                onClick = { scope.launch { pager.animateScrollToPage(initialPage + 1) } },
                enabled = idle && next != null
            ) { Icon(Icons.AutoMirrored.Filled.ArrowForward, "Nächster Titel") }
        }
    }
}

@Composable private fun GameMetadata(game: Game) {
    val fields = listOf(
        "Release" to game.release,
        "Entwickler" to game.developer,
        "Publisher" to game.publisher,
        "Engine" to game.engine,
        "Plattformen" to game.available,
        "Altersfreigabe" to game.ageRating,
        "Genre" to game.genres.orEmpty().joinToString(" · "),
        "Thema" to game.themes.orEmpty().joinToString(" · "),
    )
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("Spieldaten", Modifier.semantics { heading() }, style = MaterialTheme.typography.titleMedium)
        Surface(modifier = Modifier.fillMaxWidth(), shape = MaterialTheme.shapes.medium,
            color = MaterialTheme.colorScheme.surfaceVariant) {
            Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                fields.chunked(2).forEach { row ->
                    Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                        row.forEach { (label, value) -> Metadata(label, value, Modifier.weight(1f), emphasizeLabel = true) }
                    }
                }
            }
        }
    }
}

@Composable private fun Metadata(label: String, value: String, modifier: Modifier = Modifier, emphasizeLabel: Boolean = false) {
    Column(modifier, verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Text(label, style = if (emphasizeLabel) MaterialTheme.typography.labelSmall.copy(fontSize = 12.sp, fontWeight = FontWeight.Bold)
            else MaterialTheme.typography.labelSmall,
            color = if (emphasizeLabel) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant)
        Text(value.ifEmpty { "–" }, style = MaterialTheme.typography.bodyMedium)
    }
}

internal fun openBrowser(context: android.content.Context, url: String) {
    val uri = url.toUri()
    if (uri.scheme != "https" && uri.scheme != "http") return
    try { context.startActivity(Intent(Intent.ACTION_VIEW, uri).addCategory(Intent.CATEGORY_BROWSABLE)) }
    catch (_: ActivityNotFoundException) { Toast.makeText(context, "Kein Browser gefunden.", Toast.LENGTH_LONG).show() }
}

@Composable private fun QueueDialog(state: ViewerState, discard: (String) -> Unit, close: () -> Unit) {
    var removing by remember { mutableStateOf<QueuedWrite?>(null) }
    FullScreenDialog("Ausstehende Änderungen", !state.busy, close) {
        LazyColumn(Modifier.fillMaxSize().padding(20.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {
            item { Text("Änderungen bleiben auf diesem Gerät gespeichert. Bei unklarem Ausgang wird derselbe Vorgang sicher erneut geprüft. Abgelehnte Änderungen kannst du verwerfen und vom aktuellen Serverstand aus neu bearbeiten.") }
            items(state.queue, key = { it.write.key }) { entry ->
                Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Text(entry.write.game.title, style = MaterialTheme.typography.titleMedium)
                    Text(if (entry.write.deleting) "Löschen" else if (entry.write.game.id == 0) "Hinzufügen" else "Bearbeiten")
                    Text(entry.rejection ?: if (entry.attempted) "Übertragung noch nicht bestätigt" else "Lokal gespeichert")
                    if (!entry.attempted || entry.rejection != null) TextButton(onClick = { removing = entry }, enabled = !state.busy) {
                        Text("Lokale Änderung verwerfen")
                    }
                }
            }
            if (state.queue.isEmpty()) item { Text("Alle Änderungen sind synchronisiert.") }
        }
    }
    removing?.let { entry ->
        AlertDialog(onDismissRequest = { removing = null }, title = { Text("Lokale Änderung verwerfen?") },
            text = { Text("Die lokale Änderung für „${entry.write.game.title}“ wird entfernt. Anschließend gilt wieder der zuletzt geladene Serverstand.") },
            confirmButton = { TextButton(onClick = { discard(entry.write.key); removing = null }) { Text("Verwerfen") } },
            dismissButton = { TextButton(onClick = { removing = null }) { Text("Abbrechen") } })
    }
}
