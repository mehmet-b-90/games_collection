package de.gamescollection.viewer

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.selection.toggleable
import androidx.compose.material3.Button
import androidx.compose.material3.Checkbox
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import org.json.JSONObject

internal data class SteamStatus(val enabled: Boolean, val name: String?, val browserUrl: String?)

internal data class SteamPreview(val id: String, val accountName: String, val games: List<SteamImportGame>) {
    val eligible = games.filter { it.canImport }.map { it.appId }.toSet()
}

internal data class SteamImportState(
    val status: SteamStatus? = null,
    val preview: SteamPreview? = null,
    val selected: Set<Long> = emptySet(),
    val message: String? = null,
    val error: String? = null,
    val reloadRequired: Boolean = false,
    val retryOnly: Boolean = false,
)

internal data class SteamImportGame(
    val appId: Long,
    val title: String,
    val minutes: Long?,
    val previousMinutes: Long?,
    val newStatus: String,
    val existing: Boolean,
    val addCopy: Boolean,
    val canImport: Boolean,
    val igdbMatch: Boolean,
) {
    val replacesTime: Boolean get() = minutes != null && previousMinutes != null && minutes != previousMinutes
    val hint: String get() = when {
        !canImport -> "Kein Platz für ein weiteres Exemplar"
        replacesTime -> "Vorhandene Spielzeit wird ersetzt"
        !existing && !igdbMatch -> "Neuer Titel · ohne IGDB-Zuordnung"
        !existing -> "Neues Steam-Exemplar"
        addCopy -> "Steam-Exemplar ergänzen"
        else -> "Bereits in deiner Sammlung"
    }

    companion object {
        fun parse(json: JSONObject) = SteamImportGame(
            json.getLong("app_id"), json.getString("title"),
            json.optLong("minutes", -1).takeIf { it >= 0 },
            json.optLong("previous_minutes", -1).takeIf { it >= 0 },
            json.text("new_status"),
            json.getBoolean("existing"), json.getBoolean("add_copy"),
            json.getBoolean("can_import"), json.getBoolean("igdb_match"),
        )
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun SteamDialog(model: CollectionViewModel, close: () -> Unit) {
    val steam = model.steam
    val preview = steam.preview
    val busy = model.state.busy
    val context = LocalContext.current

    LaunchedEffect(model.state.server, model.state.username) { model.loadSteam() }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { model.loadSteam() }

    FullScreenDialog(if (preview == null) "Steam" else "Steam-Import", !busy, {
        model.cancelSteamPreview()
        if (preview == null) close()
    }) {
        if (preview == null) {
            LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(16.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp)) {
                if (busy) item { LinearProgressIndicator(Modifier.fillMaxWidth()) }
                item { SteamIdentity(steam.status?.name) }
                steam.message?.let { message -> item { Text(message) } }
                steam.error?.let { error -> item { SteamErrorText(error) } }
                val status = steam.status
                if (status?.name != null) {
                    item {
                        FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp),
                            verticalArrangement = Arrangement.spacedBy(6.dp)) {
                            Button(onClick = model::loadSteamPreview, enabled = !busy && status.enabled) {
                                Text("Bibliothek importieren")
                            }
                            OutlinedButton(onClick = model::unlinkSteam, enabled = !busy) {
                                Text("Verbindung trennen")
                            }
                        }
                    }
                } else if (status?.enabled == true) {
                    item {
                        Text("Die Anmeldung öffnet sich im Browser. Verwende dort dasselbe Games-Collection-Konto.")
                    }
                    item {
                        Button(onClick = { model.connectSteam { openBrowser(context, it) } }, enabled = !busy) {
                            Text("Mit Steam anmelden")
                        }
                    }
                } else if (!busy) {
                    item { OutlinedButton(onClick = model::loadSteam) { Text("Verbindung prüfen") } }
                }
            }
        } else {
            val editable = !busy && !steam.reloadRequired && !steam.retryOnly
            Column(Modifier.fillMaxSize()) {
                LazyColumn(Modifier.weight(1f), contentPadding = PaddingValues(16.dp),
                    verticalArrangement = Arrangement.spacedBy(7.dp)) {
                    item {
                        Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                            SteamIdentity(preview.accountName)
                            Text("Die Steam-Zeit wird bei ausgewählten Titeln als eigene Spielzeit gespeichert.")
                            if (busy) LinearProgressIndicator(Modifier.fillMaxWidth())
                            steam.error?.let { SteamErrorText(it) }
                            if (steam.reloadRequired) {
                                OutlinedButton(onClick = model::loadSteamPreview, enabled = !busy) { Text("Bibliothek neu laden") }
                            }
                            if (preview.games.isEmpty()) Text("Steam hat keine sichtbaren Spiele geliefert.")
                            else Text(if (preview.games.size == 1) "1 Spiel gefunden" else "${preview.games.size} Spiele gefunden",
                                style = MaterialTheme.typography.titleSmall)
                            if (preview.games.isNotEmpty()) {
                                FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                    OutlinedButton(onClick = { model.selectAllSteam(true) },
                                        enabled = editable && steam.selected.size < preview.eligible.size) { Text("Alle auswählen") }
                                    OutlinedButton(onClick = { model.selectAllSteam(false) },
                                        enabled = editable && steam.selected.isNotEmpty()) { Text("Alle abwählen") }
                                }
                            }
                        }
                    }
                    items(preview.games, key = { it.appId }) { game ->
                        SteamGameRow(game, game.appId in steam.selected, editable && game.canImport) {
                            model.selectSteam(game.appId, it)
                        }
                    }
                }
                HorizontalDivider()
                FlowRow(Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 6.dp),
                    horizontalArrangement = Arrangement.spacedBy(8.dp, Alignment.End),
                    verticalArrangement = Arrangement.Center) {
                    Text("${steam.selected.size} von ${preview.games.size} ausgewählt",
                        Modifier.align(Alignment.CenterVertically), style = MaterialTheme.typography.labelLarge)
                    TextButton(onClick = model::cancelSteamPreview, enabled = !busy) { Text("Abbrechen") }
                    Button(onClick = model::finishSteamImport,
                        enabled = !busy && !steam.reloadRequired && steam.selected.isNotEmpty()) {
                        Text(if (steam.selected.isEmpty()) "Importieren" else "${steam.selected.size} importieren")
                    }
                }
            }
        }
    }
}

@Composable
private fun SteamIdentity(name: String?) {
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
        Surface(color = MaterialTheme.colorScheme.primaryContainer, shape = MaterialTheme.shapes.medium) {
            Icon(NativeIcons.Library, null, Modifier.padding(10.dp), tint = MaterialTheme.colorScheme.onPrimaryContainer)
        }
        Column {
            Text(name ?: "Steam-Konto", style = MaterialTheme.typography.titleMedium)
            Text(if (name == null) "Keine Verbindung" else "Steam verbunden", style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}

@Composable
private fun SteamErrorText(error: String) {
    Text(error, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.error)
}

@Composable
private fun SteamGameRow(game: SteamImportGame, checked: Boolean, enabled: Boolean, toggle: (Boolean) -> Unit) {
    Surface(Modifier.fillMaxWidth(), shape = MaterialTheme.shapes.medium,
        color = if (checked) MaterialTheme.colorScheme.primaryContainer else MaterialTheme.colorScheme.surfaceVariant) {
        Row(Modifier.fillMaxWidth().toggleable(checked, enabled = enabled, role = Role.Checkbox, onValueChange = toggle)
            .padding(horizontal = 10.dp, vertical = 8.dp), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            Checkbox(checked, onCheckedChange = null, enabled = enabled)
            Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                Text(game.title, style = MaterialTheme.typography.titleSmall)
                val hint = if (game.canImport && game.newStatus.isNotEmpty()) "${game.hint} · Status: ${game.newStatus}" else game.hint
                Text(hint, style = MaterialTheme.typography.bodySmall)
                val minutes = game.minutes
                val time = when {
                    minutes == null -> "Keine Zeit verfügbar"
                    game.replacesTime -> "${formatPlaytime(requireNotNull(game.previousMinutes))} → ${formatPlaytime(minutes)}"
                    else -> formatPlaytime(minutes)
                }
                Text(time, style = MaterialTheme.typography.labelMedium)
            }
        }
    }
}
