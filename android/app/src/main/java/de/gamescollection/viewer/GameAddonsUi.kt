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

internal fun LazyListScope.copyAddons(addons: List<GameAddon>, owned: Set<Long>, enabled: Boolean,
    offered: Boolean, message: String?, retry: (() -> Unit)?, toggle: (Long, Boolean) -> Unit) {
    if (addons.isEmpty() && message == null && !offered) return
    item(key = "addons-heading") {
        Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text("DLCs und Erweiterungen", style = MaterialTheme.typography.titleMedium)
            if (offered) Text("Deine bisher gespeicherten DLCs sind vorausgewählt. Prüfe, welche zu diesem Exemplar gehören.",
                style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            if (message != null) {
                Text(message, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            retry?.let { TextButton(onClick = it, enabled = enabled) { Text("Erneut versuchen") } }
        }
    }
    items(addons.chunked(12), key = { "addons:${it.first().id}" }) { group ->
        Surface(shape = RoundedCornerShape(16.dp), color = MaterialTheme.colorScheme.surfaceVariant) {
            Column {
                group.forEachIndexed { index, addon ->
                    if (index > 0) HorizontalDivider()
                    val checked = addon.id in owned
                    Row(Modifier.fillMaxWidth().toggleable(checked, enabled = enabled,
                        role = Role.Checkbox, onValueChange = { toggle(addon.id, it) }).heightIn(min = 48.dp)
                        .padding(horizontal = 12.dp, vertical = 6.dp),
                        horizontalArrangement = Arrangement.spacedBy(12.dp),
                        verticalAlignment = Alignment.CenterVertically) {
                        Column(Modifier.weight(1f)) {
                            Text(addon.title, style = MaterialTheme.typography.titleSmall)
                            Text(addon.description, style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                        Checkbox(checked, onCheckedChange = null, enabled = enabled)
                    }
                }
            }
        }
    }
}
