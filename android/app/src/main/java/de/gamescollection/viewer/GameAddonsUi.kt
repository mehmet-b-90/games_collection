package de.gamescollection.viewer

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyListScope
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.CancellationException

internal suspend fun loadGameAddons(client: ApiClient, id: Int): Result<List<GameAddon>> = try {
    Result.success(client.igdbAddons(id))
} catch (error: CancellationException) {
    throw error
} catch (error: Exception) {
    Result.failure(error)
}

internal fun LazyListScope.gameAddons(addons: List<GameAddon>, owned: Set<Long>, editing: Boolean,
    enabled: Boolean, message: String?, action: Pair<String, () -> Unit>?, actionEnabled: Boolean,
    toggle: (Long, Boolean) -> Unit) {
    if (addons.isEmpty() && message == null && action == null) return
    item(key = "addons-heading") {
        Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text("DLCs und Erweiterungen", style = MaterialTheme.typography.titleMedium)
            if (addons.isNotEmpty()) {
                val count = if (editing) "${owned.size} von ${addons.size} im Besitz" else "${addons.size} im Besitz"
                Text(count, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            if (message != null) {
                Text(message, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            action?.let { (label, run) -> TextButton(onClick = run, enabled = actionEnabled) { Text(label) } }
        }
    }
    items(addons.chunked(12), key = { "addons:${it.first().id}" }) { group ->
        Surface(shape = RoundedCornerShape(16.dp), color = MaterialTheme.colorScheme.surfaceVariant) {
            Column {
                group.forEachIndexed { index, addon ->
                    if (index > 0) HorizontalDivider()
                    val checked = addon.id in owned
                    val choice = if (editing) Modifier.toggleable(checked, enabled = enabled,
                        role = Role.Checkbox, onValueChange = { toggle(addon.id, it) }) else Modifier
                    Row(Modifier.fillMaxWidth().then(choice).heightIn(min = 48.dp)
                        .padding(horizontal = 12.dp, vertical = 6.dp),
                        horizontalArrangement = Arrangement.spacedBy(12.dp),
                        verticalAlignment = Alignment.CenterVertically) {
                        Column(Modifier.weight(1f)) {
                            Text(addon.title, style = MaterialTheme.typography.titleSmall)
                            Text(addon.description, style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                        if (editing) Checkbox(checked, onCheckedChange = null, enabled = enabled)
                    }
                }
            }
        }
    }
}
