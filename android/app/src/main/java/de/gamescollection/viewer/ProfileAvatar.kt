package de.gamescollection.viewer

import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONObject

private val avatarPresetId = Regex("[a-z]+(?:-[a-z]+)*")
private val presetPath = Regex("/static/avatars/[a-z]+(?:-[a-z]+)*\\.webp")
private val photoPath = Regex("/api/avatars/[1-9][0-9]*/[0-9a-f]{64}")

data class AccountAvatar(val preset: String = "", val url: String = "") {
    companion object {
        fun fromJson(json: JSONObject?) = AccountAvatar(
            json?.text("avatar_preset").orEmpty(), json?.text("avatar_url").orEmpty())
    }
}

data class AvatarPreset(val id: String, val label: String, val url: String) {
    companion object {
        internal fun fromSession(session: JSONObject): List<AvatarPreset> {
            if (session.optJSONObject("capabilities")?.optBoolean("profile_avatars") != true) return emptyList()
            return session.optJSONArray("avatar_presets")?.objects().orEmpty().mapNotNull { item ->
                val preset = AvatarPreset(item.text("id"), item.text("label"), item.text("url"))
                preset.takeIf { avatarPresetId.matches(it.id) && it.label.isNotBlank() &&
                    it.url == "/static/avatars/${it.id}.webp" }
            }
        }
    }
}

internal data class AvatarChange(val preset: String? = null, val photo: String? = null) {
    fun json(): JSONObject = if (photo != null) JSONObject().put("photo", photo)
        else JSONObject().put("preset", preset ?: JSONObject.NULL)
}

@Composable
internal fun ProfileAvatarImage(username: String, url: String, modifier: Modifier, photo: String? = null) {
    Surface(modifier = modifier, shape = CircleShape, color = MaterialTheme.colorScheme.primaryContainer) {
        Box(contentAlignment = Alignment.Center) {
            Text(username.take(1).uppercase(), style = MaterialTheme.typography.titleMedium)
            when {
                photo != null -> JpegPreview(photo, null, Modifier.matchParentSize())
                presetPath.matches(url) || photoPath.matches(url) ->
                    ServerImage(url, null, Modifier.matchParentSize())
            }
        }
    }
}

@Composable
internal fun ProfileAvatarEditor(state: ViewerState, save: (AvatarChange) -> Unit, close: () -> Unit) {
    val context = LocalContext.current.applicationContext
    val scope = rememberCoroutineScope()
    var choice by rememberSaveable { mutableStateOf<String?>(null) }
    var photo by rememberSaveable { mutableStateOf<String?>(null) }
    var reading by remember { mutableStateOf(false) }
    var error by rememberSaveable { mutableStateOf<String?>(null) }
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri ->
        if (uri != null && !reading && !state.busy && state.connected) {
            reading = true
            error = null
            scope.launch {
                try {
                    photo = withContext(Dispatchers.IO) { prepareJpeg(context, uri, square = true) }
                    choice = null
                } catch (cancelled: CancellationException) {
                    throw cancelled
                } catch (_: Exception) {
                    error = "Dieses Bild konnte nicht geladen werden. Wähle bitte ein anderes Bild."
                } finally {
                    reading = false
                }
            }
        }
    }
    val enabled = state.connected && !state.busy && !reading
    val selectedPreset = if (photo == null) choice ?: state.avatar.preset else ""
    val previewUrl = when (val preset = choice) {
        null -> state.avatar.url
        else -> state.avatarPresets.firstOrNull { it.id == preset }?.url.orEmpty()
    }
    val change = when {
        photo != null -> AvatarChange(photo = photo)
        choice == "" && state.avatar.url.isNotEmpty() -> AvatarChange()
        selectedPreset.isNotEmpty() && selectedPreset != state.avatar.preset -> AvatarChange(preset = selectedPreset)
        else -> null
    }
    FullScreenDialog("Profilbild", !state.busy && !reading, close) {
        Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(20.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp)) {
            Row(horizontalArrangement = Arrangement.spacedBy(12.dp), verticalAlignment = Alignment.CenterVertically) {
                ProfileAvatarImage(state.username.orEmpty(), previewUrl, Modifier.size(64.dp), photo)
                Text("Sichtbar für dich und bestätigte Freunde.", color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            Text("Gaming-Avatar wählen", style = MaterialTheme.typography.titleMedium)
            Column(Modifier.selectableGroup(), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                state.avatarPresets.chunked(3).forEach { row ->
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        row.forEach { preset ->
                            val selected = selectedPreset == preset.id
                            val shape = RoundedCornerShape(12.dp)
                            Surface(
                                Modifier.weight(1f).selectable(selected, enabled = enabled, role = Role.RadioButton) {
                                    choice = preset.id
                                    photo = null
                                    error = null
                                },
                                shape = shape,
                                color = if (selected) MaterialTheme.colorScheme.primaryContainer else MaterialTheme.colorScheme.surface,
                                border = BorderStroke(1.dp, if (selected) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.outline)
                            ) {
                                Column(Modifier.padding(horizontal = 4.dp, vertical = 10.dp),
                                    horizontalAlignment = Alignment.CenterHorizontally,
                                    verticalArrangement = Arrangement.spacedBy(6.dp)) {
                                    ProfileAvatarImage("", preset.url, Modifier.size(54.dp))
                                    Text(preset.label, textAlign = TextAlign.Center, style = MaterialTheme.typography.labelMedium)
                                }
                            }
                        }
                        repeat(3 - row.size) { Spacer(Modifier.weight(1f)) }
                    }
                }
            }
            OutlinedButton(onClick = {
                picker.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly))
            }, enabled = enabled, modifier = Modifier.fillMaxWidth()) { Text("Eigenes Bild wählen") }
            TextButton(onClick = {
                choice = ""
                photo = null
                error = null
            }, enabled = enabled && (previewUrl.isNotEmpty() || photo != null)) { Text("Standardbild verwenden") }
            if (reading || state.busy) LinearProgressIndicator(Modifier.fillMaxWidth())
            (error ?: state.error)?.let { Text(it, color = MaterialTheme.colorScheme.error) }
            if (!state.connected) Text("Zum Speichern bitte mit dem Server verbinden.")
            Button(onClick = { change?.let(save) }, enabled = enabled && change != null,
                modifier = Modifier.fillMaxWidth()) { Text("Profilbild speichern") }
        }
    }
}
