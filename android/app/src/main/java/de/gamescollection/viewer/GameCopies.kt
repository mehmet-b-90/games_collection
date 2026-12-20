package de.gamescollection.viewer

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material.icons.filled.Edit
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

@Composable internal fun GameCopiesList(game: Game, enabled: Boolean,
    add: () -> Unit, edit: (Int) -> Unit, remove: (Int) -> Unit) {
    val copies = game.ownedCopies
    val names = game.igdbAddons.orEmpty().associate { it.id to it.title }
    Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically) {
            Text("Mein Besitz", style = MaterialTheme.typography.titleMedium)
            Text("${copies.size} ${if (copies.size == 1) "Exemplar" else "Exemplare"}", style = MaterialTheme.typography.bodySmall)
        }
        if (copies.isEmpty()) Text("Noch keine Exemplare erfasst.", color = MaterialTheme.colorScheme.onSurfaceVariant)
        else Surface(shape = RoundedCornerShape(16.dp), color = MaterialTheme.colorScheme.surfaceVariant) {
            Column(Modifier.padding(horizontal = 12.dp)) {
                copies.forEachIndexed { index, copy ->
                    if (index > 0) HorizontalDivider()
                    Row(Modifier.fillMaxWidth().padding(vertical = 12.dp), verticalAlignment = Alignment.CenterVertically) {
                        Icon(if (copy.format == "Digital") NativeIcons.Download else NativeIcons.Disc,
                            contentDescription = null, tint = MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier = Modifier.size(20.dp))
                        Spacer(Modifier.width(12.dp))
                        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                            Text(copy.platform, style = MaterialTheme.typography.titleSmall)
                            Text("${copy.format} · ${copy.edition.ifEmpty { "Ohne Ausgabenangabe" }}",
                                style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            val addons = game.addonsForCopy(copy).sorted()
                            Text(addons.joinToString(" · ") { names[it] ?: "DLC #$it" }.ifEmpty { "Keine DLCs ausgewählt" },
                                style = MaterialTheme.typography.bodySmall, color = if (addons.isEmpty())
                                    MaterialTheme.colorScheme.onSurfaceVariant else MaterialTheme.colorScheme.primary)
                        }
                        val name = listOf(copy.platform, copy.format, copy.edition).filter(String::isNotEmpty).joinToString(" · ")
                        IconButton(onClick = { edit(index) }, enabled = enabled) { Icon(Icons.Default.Edit, "$name bearbeiten") }
                        IconButton(onClick = { remove(index) }, enabled = enabled) { Icon(Icons.Default.Delete, "$name entfernen") }
                    }
                }
            }
        }
        OutlinedButton(onClick = add, enabled = enabled && copies.size < 100, modifier = Modifier.fillMaxWidth()) {
            Icon(Icons.Default.Add, null); Spacer(Modifier.width(8.dp)); Text("Exemplar hinzufügen")
        }
        Text("Status und Bewertung gelten gemeinsam für dieses Spiel.", style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}

internal data class CopyDlcOptions(val catalog: List<GameAddon>, val selection: Set<Long>, val offered: Set<Long>,
    val writeExplicit: Boolean, val selectable: Boolean, val message: String?, val retry: (() -> Unit)?)

@Composable internal fun GameCopyEditor(title: String, original: GameCopy?, platforms: List<String>,
    defaultFormat: String, enabled: Boolean, editingGame: Boolean, dismissible: Boolean,
    addons: CopyDlcOptions, close: () -> Unit, save: (GameCopy) -> Unit) {
    var platform by rememberSaveable { mutableStateOf(original?.platform ?: platforms.firstOrNull().orEmpty()) }
    var format by rememberSaveable { mutableStateOf(original?.format ?: defaultFormat) }
    var edition by rememberSaveable { mutableStateOf(original?.edition.orEmpty()) }
    val initial = addons.selection + addons.offered
    var selectedIds by rememberSaveable { mutableStateOf(initial.toLongArray()) }
    val selected = selectedIds.toSet()
    val resolve = original?.resolveUnassignedAddons == true || addons.offered.isNotEmpty()
    val known = addons.catalog.mapTo(mutableSetOf()) { it.id }
    val choices = addons.catalog + (initial + selected).filterNot { it in known }.sorted()
        .map { GameAddon(it, "DLC #$it", "dlc", null) }
    FullScreenDialog(if (original == null) "Exemplar hinzufügen" else "Exemplar bearbeiten", dismissible, close) {
        LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(20.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp)) {
            item {
                Column(verticalArrangement = Arrangement.spacedBy(16.dp)) {
                    Text(title, style = MaterialTheme.typography.titleLarge)
                    ChoiceField("Plattform", platform, platforms, enabled = enabled) { platform = it }
                    ChoiceField("Format", format, listOf("Digital", "Physisch"), enabled = enabled) { format = it }
                    FormTextField(edition, { edition = it.take(80) }, "Ausgabe (optional)", Modifier.fillMaxWidth(),
                        placeholder = "z. B. Collector’s Edition", enabled = enabled)
                }
            }
            copyAddons(choices, selected, enabled && addons.selectable, resolve, addons.message, addons.retry) { id, checked ->
                selectedIds = (if (checked) selected + id else selected - id).toLongArray()
            }
            item {
                Button(onClick = {
                    val ids = if (addons.writeExplicit || resolve || selected != initial) selected else original?.ownedAddonIds
                    save(GameCopy(platform, format, edition.trim(), ids, resolve))
                }, enabled = enabled && platform in platforms, modifier = Modifier.fillMaxWidth()) {
                    Text(if (editingGame) "Übernehmen" else "Exemplar speichern")
                }
                TextButton(onClick = close, enabled = dismissible, modifier = Modifier.fillMaxWidth()) { Text("Abbrechen") }
            }
        }
    }
}
