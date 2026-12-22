package de.gamescollection.viewer

import android.net.Uri
import android.widget.Toast
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowRight
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp

@Composable
internal fun ModeSelection(busy: Boolean, chooseLocal: () -> Unit, chooseServer: () -> Unit) {
    Box(Modifier.fillMaxSize().safeDrawingPadding(), contentAlignment = Alignment.Center) {
        Column(Modifier.widthIn(max = 480.dp).fillMaxWidth().verticalScroll(rememberScrollState()).padding(26.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                BrandIcon(44.dp)
                Text("Games Collection", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
            }
            Text("Wie möchtest du starten?", style = MaterialTheme.typography.headlineLarge, fontWeight = FontWeight.Bold)
            ModeOption("Eigenständig", "Deine Sammlung bleibt auf diesem Gerät.", NativeIcons.Phone, busy, chooseLocal)
            ModeOption("Mit Server verbinden", "Sammlung mit Web und anderen Geräten synchronisieren.",
                NativeIcons.Server, busy, chooseServer)
        }
    }
}

@Composable
private fun ModeOption(title: String, description: String, icon: ImageVector, busy: Boolean, choose: () -> Unit) {
    OutlinedCard(onClick = choose, enabled = !busy, modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(16.dp)) {
        Row(Modifier.padding(12.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            Surface(shape = RoundedCornerShape(12.dp), color = MaterialTheme.colorScheme.primaryContainer) {
                Box(Modifier.size(36.dp), contentAlignment = Alignment.Center) { Icon(icon, null, Modifier.size(20.dp)) }
            }
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                Text(title, style = MaterialTheme.typography.titleMedium)
                Text(description, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            Icon(Icons.AutoMirrored.Filled.KeyboardArrowRight, null)
        }
    }
}

@Composable
internal fun LocalIgdbForm(busy: Boolean, status: String?, save: (String, String) -> Unit, skip: (() -> Unit)? = null) {
    val context = LocalContext.current
    var clientId by remember { mutableStateOf("") }
    var token by remember { mutableStateOf("") }
    Column(Modifier.widthIn(max = 480.dp).fillMaxWidth().verticalScroll(rememberScrollState()).padding(24.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Text("Mit deinem eigenen Zugang findest du Spiele per Titelsuche und übernimmst ihre Daten.",
            color = MaterialTheme.colorScheme.onSurfaceVariant)
        status?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
        FormTextField(clientId, { clientId = it.take(128) }, label = "Client-ID", singleLine = true,
            enabled = !busy, modifier = Modifier.fillMaxWidth())
        FormTextField(token, { token = it.take(512) }, label = "App Access Token", singleLine = true,
            enabled = !busy, modifier = Modifier.fillMaxWidth(), visualTransformation = PasswordVisualTransformation(),
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password))
        Button(onClick = { save(clientId, token) }, modifier = Modifier.fillMaxWidth(),
            enabled = !busy && clientId.isNotBlank() && token.isNotBlank()) { Text("Zugang prüfen und speichern") }
        TextButton(onClick = { openBrowser(context, "https://api-docs.igdb.com/#getting-started") }, enabled = !busy) {
            Text("IGDB-Anleitung öffnen")
        }
        if (skip != null) TextButton(onClick = skip, enabled = !busy, modifier = Modifier.align(Alignment.CenterHorizontally)) {
            Text("Später einrichten")
        }
        if (busy) LinearProgressIndicator(Modifier.fillMaxWidth())
    }
}

@Composable
internal fun LocalBackupActions(model: CollectionViewModel) {
    val context = LocalContext.current
    var selected by rememberSaveable { mutableStateOf<Uri?>(null) }
    val exportPicker = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/json")) { uri ->
        if (uri != null) model.exportLocal(uri) {
            Toast.makeText(context, "Sammlung exportiert.", Toast.LENGTH_SHORT).show()
        }
    }
    val importPicker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri -> selected = uri }
    OutlinedButton(onClick = { exportPicker.launch("Games-Collection-Sicherung.json") },
        enabled = !model.state.busy, modifier = Modifier.fillMaxWidth()) { Text("Sammlung exportieren") }
    OutlinedButton(onClick = { importPicker.launch(arrayOf("application/json", "text/plain", "application/octet-stream")) },
        enabled = !model.state.busy, modifier = Modifier.fillMaxWidth()) { Text("Sammlung wiederherstellen") }
    selected?.let { uri ->
        AlertDialog(onDismissRequest = { if (!model.state.busy) selected = null },
            title = { Text("Lokale Sammlung ersetzen?") },
            text = { Text("Die Sicherung ersetzt deine lokalen Spiele, eigenen Cover und die Wunschliste. Exportiere vorher den aktuellen Stand, wenn du ihn behalten möchtest.") },
            confirmButton = {
                TextButton(onClick = {
                    selected = null
                    model.restoreLocal(uri) {
                        Toast.makeText(context, "Sammlung wiederhergestellt.", Toast.LENGTH_SHORT).show()
                    }
                }, enabled = !model.state.busy) { Text("Wiederherstellen") }
            },
            dismissButton = { TextButton(onClick = { selected = null }, enabled = !model.state.busy) { Text("Abbrechen") } })
    }
}
