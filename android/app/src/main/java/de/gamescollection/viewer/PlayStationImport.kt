package de.gamescollection.viewer

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.CancellationException
import org.json.JSONArray
import org.json.JSONObject

private val ranks = linkedMapOf("platinum" to "Platin", "gold" to "Gold", "silver" to "Silber", "bronze" to "Bronze")
private const val keepTime = "Vorhandene Zeit behalten"
private const val replaceTime = "Mit PlayStation-Zeit überschreiben"

data class PlayStationTrophyProgress(val id: String, val progress: Int, val earned: Map<String, Int>, val total: Int) {
    internal fun json() = JSONObject().put("id", id).put("progress", progress).put("earned", JSONObject(earned)).put("total", total)

    companion object {
        internal fun parse(json: JSONObject): PlayStationTrophyProgress {
            val earned = json.getJSONObject("earned")
            return PlayStationTrophyProgress(json.getString("id"), json.getInt("progress"),
                ranks.keys.associateWith { earned.getInt(it) }, json.getInt("total"))
        }
    }
}

data class PlayStationPlatform(val platform: String, val minutes: Long?, val trophies: List<PlayStationTrophyProgress>) {
    internal fun json() = JSONObject().put("platform", platform).put("minutes", minutes ?: JSONObject.NULL)
        .put("trophies", JSONArray(trophies.map { it.json() }))

    companion object {
        internal fun parse(json: JSONObject) = PlayStationPlatform(json.getString("platform"), json.psMinutes("minutes"),
            json.getJSONArray("trophies").objects().map(PlayStationTrophyProgress::parse))
    }
}

internal data class PlayStationTrophy(val name: String, val rank: String, val earned: Boolean, val description: String) {
    companion object {
        fun parse(json: JSONObject) = PlayStationTrophy(json.getString("name"), json.getString("rank"),
            json.getBoolean("earned"), json.text("description"))
    }
}

private fun JSONObject.psMinutes(field: String) = optLong(field, -1).takeIf { it >= 0 }

internal data class PlayStationImportGame(
    val id: Int, val title: String, val platforms: List<String>, val addsCopy: Boolean,
    val canImport: Boolean, val reason: String, val minutes: Long?, val previous: Long?,
    val existing: Boolean, val refreshTrophies: Boolean, val igdbMatch: Boolean, val addsCover: Boolean,
    val addsMetadata: Boolean,
) {
    val conflict: Boolean get() = minutes != null && previous != null && minutes != previous
    val action: String
        get() {
            if (reason.isNotEmpty()) return reason
            val action = when {
                addsCopy && existing -> "Digitales Exemplar ergänzen"
                addsCopy && !igdbMatch -> "Neuer Titel · Digital · Ohne IGDB-Zuordnung"
                addsCopy -> "Neuer Titel · Digital"
                refreshTrophies -> "Trophäen und Fortschritt aktualisieren"
                else -> "Vorhandenes Exemplar"
            }
            return listOfNotNull(action, "Cover ergänzen".takeIf { addsCover },
                "IGDB-Daten ergänzen".takeIf { addsMetadata }).joinToString(" · ")
        }

    companion object {
        fun parse(json: JSONObject) = PlayStationImportGame(json.getInt("id"), json.getString("title"),
            json.getJSONArray("platforms").strings(), json.getJSONArray("add_platforms").length() > 0,
            json.getBoolean("can_import"), json.text("reason"), json.psMinutes("minutes"),
            json.psMinutes("previous_minutes"), json.getBoolean("existing"), json.getBoolean("refresh_trophies"),
            json.getBoolean("igdb_match"), json.optBoolean("add_cover"), json.optBoolean("add_metadata"))
    }
}

internal data class PlayStationPreview(
    val id: String, val accountName: String, val games: List<PlayStationImportGame>,
    val warnings: List<String>, val skipped: Int,
) {
    val eligible = games.filter { it.canImport }.map { it.id }.toSet()

    companion object {
        fun parse(json: JSONObject) = PlayStationPreview(json.getString("preview_id"), json.getString("account_name"),
            json.getJSONArray("games").objects().map(PlayStationImportGame::parse),
            json.getJSONArray("warnings").strings(), json.getInt("skipped"))
    }
}

internal data class PlayStationImportState(
    val preview: PlayStationPreview? = null,
    val selected: Set<Int> = emptySet(),
    val replace: Set<Int> = emptySet(),
    val message: String? = null,
    val error: String? = null,
    val retryOnly: Boolean = false,
    val refreshingTrophies: Boolean = false,
    val trophyCodeRequired: Boolean = false,
) {
    val replacements get() = replace.intersect(selected)
}

internal data class PlayStationTrophyRefresh(val checked: Int, val matched: Int, val updated: Int, val changed: Int) {
    val message: String get() = when {
        checked == 0 -> "Keine PS4- oder PS5-Exemplare in deiner Sammlung."
        matched == 0 -> "Für deine PS4- und PS5-Exemplare wurden keine passenden Trophäen gefunden."
        else -> "Trophäen bei $matched von $checked Titeln abgeglichen. $updated aktualisiert."
    } + if (changed > 0) " Zwischenzeitlich bearbeitete Titel wurden übersprungen." else ""

    companion object {
        fun parse(json: JSONObject) = PlayStationTrophyRefresh(json.getInt("checked"), json.getInt("matched"),
            json.getInt("updated"), json.getInt("changed_during_refresh"))
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable internal fun PlayStationDialog(model: CollectionViewModel, close: () -> Unit) {
    val state = model.playStation
    val busy = model.state.busy
    val preview = state.preview
    val context = LocalContext.current
    var code by remember(model.state.server, model.state.username) { mutableStateOf("") }
    val dismiss = {
        model.cancelPlayStationPreview()
        if (preview == null) close()
    }
    FullScreenDialog(if (state.refreshingTrophies) "PlayStation-Trophäen" else "PlayStation-Bibliothek", !busy, dismiss) {
        Column(Modifier.fillMaxSize()) {
            LazyColumn(Modifier.weight(1f), contentPadding = PaddingValues(16.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp)) {
                if (busy) item { LinearProgressIndicator(Modifier.fillMaxWidth()) }
                state.error?.let { error -> item { Text(error, color = MaterialTheme.colorScheme.error) } }
                state.message?.let { message -> item { Text(message) } }
                if (preview == null && !state.refreshingTrophies && model.state.supportsPlayStationTrophyRefresh) {
                    item {
                        OutlinedButton(onClick = { code = ""; model.refreshPlayStationTrophies() }, enabled = !busy) {
                            Text("Trophäen aktualisieren")
                        }
                    }
                }
                if (state.refreshingTrophies && !state.trophyCodeRequired && state.error != null) {
                    item {
                        OutlinedButton(onClick = { model.refreshPlayStationTrophies() }, enabled = !busy) {
                            Text("Erneut versuchen")
                        }
                    }
                }
                if (preview == null && (!state.refreshingTrophies || state.trophyCodeRequired)) {
                    item {
                        Text("Melde dich bei PlayStation an. Öffne im selben Browser den Sitzungscode bei Sony und füge den Wert aus npsso hier ein.")
                        FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            TextButton(onClick = { openBrowser(context, "https://www.playstation.com/de-de/") }, enabled = !busy) {
                                Text("PlayStation öffnen")
                            }
                            TextButton(onClick = { openBrowser(context, "https://ca.account.sony.com/api/v1/ssocookie") }, enabled = !busy) {
                                Text("Sitzungscode bei Sony")
                            }
                        }
                        FormTextField(code, { code = it.trim().take(64) }, "PlayStation-Sitzungscode",
                            Modifier.fillMaxWidth(), enabled = !busy, visualTransformation = PasswordVisualTransformation(),
                            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password, autoCorrectEnabled = false))
                        Button(onClick = {
                            if (state.refreshingTrophies) model.refreshPlayStationTrophies(code)
                            else model.loadPlayStationPreview(code)
                            code = ""
                        }, enabled = !busy && code.length == 64, modifier = Modifier.padding(top = 8.dp)) {
                            Text(if (state.refreshingTrophies) "Trophäen aktualisieren" else "Bibliothek laden")
                        }
                    }
                } else if (preview != null) {
                    val editable = !busy && !state.retryOnly
                    item {
                        Text(preview.accountName, style = MaterialTheme.typography.titleMedium)
                        preview.warnings.forEach { Text(it, color = MaterialTheme.colorScheme.onSurfaceVariant) }
                        if (preview.skipped > 0) Text("${preview.skipped} Titel mit Abozugang oder ungeklärter Lizenz ausgelassen.")
                        if (preview.games.isEmpty()) Text("Keine importierbaren PlayStation-Spiele gefunden.")
                        else {
                            Text("${state.selected.size} von ${preview.games.size} ausgewählt")
                            FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                                TextButton(onClick = { model.selectAllPlayStation(true) }, enabled = editable) { Text("Alle auswählen") }
                                TextButton(onClick = { model.selectAllPlayStation(false) }, enabled = editable) { Text("Alle abwählen") }
                            }
                        }
                    }
                    items(preview.games, key = { it.id }) { game ->
                        PlayStationImportRow(game, game.id in state.selected, game.id in state.replace, editable,
                            { model.selectPlayStation(game.id, it) }, { model.replacePlayStationTime(game.id, it) })
                    }
                }
            }
            if (preview != null) {
                HorizontalDivider()
                FlowRow(Modifier.fillMaxWidth().padding(12.dp), horizontalArrangement = Arrangement.End) {
                    TextButton(onClick = dismiss, enabled = !busy) { Text("Abbrechen") }
                    Button(onClick = model::finishPlayStationImport, enabled = !busy && state.selected.isNotEmpty()) {
                        Text("Auswahl übernehmen")
                    }
                }
            }
        }
    }
}

@Composable private fun PlayStationImportRow(game: PlayStationImportGame, selected: Boolean, replace: Boolean,
    editable: Boolean, select: (Boolean) -> Unit, replaceTimeChoice: (Boolean) -> Unit) {
    OutlinedCard(Modifier.fillMaxWidth()) {
        Row(Modifier.fillMaxWidth().toggleable(selected, enabled = editable && game.canImport,
            role = Role.Checkbox, onValueChange = select).padding(10.dp), verticalAlignment = Alignment.CenterVertically) {
            Checkbox(selected, null, enabled = editable && game.canImport)
            Column(Modifier.padding(start = 8.dp)) {
                Text(game.title, style = MaterialTheme.typography.titleSmall)
                Text((game.platforms + game.action).joinToString(" · "), style = MaterialTheme.typography.bodySmall)
            }
        }
        Column(Modifier.fillMaxWidth().padding(start = 36.dp, end = 12.dp, bottom = 10.dp),
            verticalArrangement = Arrangement.spacedBy(4.dp)) {
            game.previous?.let { Text("Gespeichert ${formatPlaytime(it)}") }
            Text(game.minutes?.let { "PlayStation ${formatPlaytime(it)}" } ?: "Keine PlayStation-Spielzeit verfügbar")
            if (game.conflict && game.canImport) {
                ChoiceField("Eigene Spielzeit überschreiben?", if (replace) replaceTime else keepTime,
                    listOf(keepTime, replaceTime), enabled = editable) { replaceTimeChoice(it == replaceTime) }
            }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable internal fun PlayStationGameDetails(game: Game, client: ApiClient?) {
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("PlayStation", style = MaterialTheme.typography.titleMedium)
        for (platform in game.playStation.filter { it.platform in game.ownedPlatforms }) {
            OutlinedCard(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Text(platform.platform, style = MaterialTheme.typography.titleSmall)
                    Text(platform.minutes?.let { "PlayStation-Spielzeit ${formatPlaytime(it)}" }
                        ?: "Keine PlayStation-Spielzeit verfügbar")
                    for (set in platform.trophies) {
                        Text("Trophäenfortschritt ${set.progress} % · ${set.earned.values.sum()} von ${set.total}")
                        LinearProgressIndicator(progress = { set.progress / 100f }, modifier = Modifier.fillMaxWidth())
                        FlowRow(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                            ranks.forEach { (key, label) -> Text("$label ${set.earned[key] ?: 0}", style = MaterialTheme.typography.bodySmall) }
                        }
                        key(set) { TrophyDetails(game.id, if (platform.platform == "PlayStation 4") "PS4" else "PS5", set.id, client) }
                    }
                }
            }
        }
    }
}

@Composable private fun TrophyDetails(gameId: Int, platform: String, id: String, client: ApiClient?) {
    if (client == null) return
    var expanded by remember(gameId, platform, id, client) { mutableStateOf(false) }
    var result by remember(gameId, platform, id, client) { mutableStateOf<List<PlayStationTrophy>?>(null) }
    var error by remember(gameId, platform, id, client) { mutableStateOf<String?>(null) }
    LaunchedEffect(gameId, platform, id, client, expanded) {
        if (expanded && result == null) {
            error = null
            try {
                result = client.playStationTrophies(gameId, platform, id)
            } catch (failure: CancellationException) {
                throw failure
            } catch (failure: Exception) {
                error = (failure as? ApiException)?.message ?: "Trophäen konnten nicht geladen werden."
            }
        }
    }
    TextButton(onClick = { expanded = !expanded }) { Text(if (expanded) "Trophäen ausblenden" else "Einzelne Trophäen") }
    if (expanded) {
        val entries = result
        when {
            error != null -> Text(error.orEmpty(), color = MaterialTheme.colorScheme.error)
            entries == null -> LinearProgressIndicator(Modifier.fillMaxWidth())
            entries.isEmpty() -> Text("Keine einzelnen Trophäen verfügbar.")
            else -> entries.forEach { trophy ->
                HorizontalDivider()
                Text(trophy.name, style = MaterialTheme.typography.titleSmall)
                Text("${ranks[trophy.rank].orEmpty()} · ${if (trophy.earned) "Freigeschaltet" else "Offen"}",
                    style = MaterialTheme.typography.bodySmall)
                if (trophy.description.isNotEmpty()) Text(trophy.description, style = MaterialTheme.typography.bodySmall)
            }
        }
    }
}
