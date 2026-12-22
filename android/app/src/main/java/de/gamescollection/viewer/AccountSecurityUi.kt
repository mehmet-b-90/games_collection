package de.gamescollection.viewer

import android.content.ClipData
import android.content.ClipboardManager
import android.graphics.BitmapFactory
import android.os.PersistableBundle
import android.util.Base64
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONObject

private enum class SecurityStep { STATUS, START, SETUP, RECOVERY_CODES, RENEW, DISABLE }

@Composable
internal fun SecurityDialog(client: ApiClient?, close: () -> Unit) {
    val scope = rememberCoroutineScope()
    val context = LocalContext.current
    var enrolled by remember(client) { mutableStateOf<Boolean?>(null) }
    var recentRecovery by remember(client) { mutableStateOf(false) }
    var step by remember(client) { mutableStateOf(SecurityStep.STATUS) }
    var setup by remember(client) { mutableStateOf<JSONObject?>(null) }
    var recoveryCodes by remember(client) { mutableStateOf("") }
    var busy by remember(client) { mutableStateOf(false) }
    var error by remember(client) { mutableStateOf<String?>(null) }
    var notice by remember(client) { mutableStateOf<String?>(null) }
    var factorPassword by remember(client, step) { mutableStateOf("") }
    var code by remember(client, step) { mutableStateOf("") }
    var currentPassword by remember(client) { mutableStateOf("") }
    var newPassword by remember(client) { mutableStateOf("") }
    var confirmation by remember(client) { mutableStateOf("") }

    fun runRequest(block: suspend (ApiClient) -> Unit) {
        if (client == null || busy) return
        busy = true
        error = null
        notice = null
        scope.launch {
            try {
                block(client)
            } catch (failure: CancellationException) {
                throw failure
            } catch (failure: ApiException) {
                error = failure.message
            } catch (_: Exception) {
                error = "Die Sicherheitsanfrage konnte nicht verarbeitet werden. Prüfe deine Serververbindung."
            } finally {
                busy = false
            }
        }
    }

    fun show(next: SecurityStep) {
        step = next
        error = null
        notice = null
        if (next != SecurityStep.SETUP) setup = null
        if (next != SecurityStep.RECOVERY_CODES) recoveryCodes = ""
    }

    fun showCodes(result: JSONObject) {
        val codes = result.getJSONArray("recovery_codes")
        show(SecurityStep.RECOVERY_CODES)
        recoveryCodes = (0 until codes.length()).joinToString("\n") { codes.getString(it) }
        enrolled = true
    }

    fun copy(label: String, text: String) {
        val clipboard = context.getSystemService(ClipboardManager::class.java)
        val clip = ClipData.newPlainText(label, text)
        clip.description.extras = PersistableBundle().apply { putBoolean("android.content.extra.IS_SENSITIVE", true) }
        clipboard.setPrimaryClip(clip)
        notice = "$label kopiert."
    }

    suspend fun load(api: ApiClient) {
        val result = withContext(Dispatchers.IO) { api.totpStatus() }
        enrolled = result.getBoolean("enabled")
        recentRecovery = result.optBoolean("recent_recovery")
    }

    LaunchedEffect(client) { runRequest { load(it) } }
    FullScreenDialog("Sicherheit", !busy, close) {
        Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(24.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)) {
            if (client == null) {
                Text("Verbinde dich mit einem aktuellen Games-Collection-Server, um die Sicherheitseinstellungen zu öffnen.")
                return@Column
            }
            Text("Zwei-Faktor-Anmeldung", style = MaterialTheme.typography.titleLarge)
            when (step) {
                SecurityStep.STATUS -> when (enrolled) {
                    null -> if (!busy) TextButton(onClick = {
                        runRequest { load(it) }
                    }) { Text("Erneut laden") }
                    true -> {
                        Text("Aktiv. Für neue Anmeldungen im Web und in Android ist ein zweiter Faktor erforderlich.")
                        OutlinedButton(enabled = !busy, onClick = { show(SecurityStep.RENEW) }) {
                            Text("Wiederherstellungscodes erneuern")
                        }
                        OutlinedButton(enabled = !busy, onClick = { show(SecurityStep.DISABLE) }) { Text("Deaktivieren") }
                    }
                    false -> {
                        Text("Aus. Bei der Anmeldung kannst du zusätzlich einen Authenticator-Code verlangen.")
                        Button(enabled = !busy, onClick = { show(SecurityStep.START) }) { Text("Einrichten") }
                    }
                }
                SecurityStep.START, SecurityStep.RENEW, SecurityStep.DISABLE -> {
                    val starting = step == SecurityStep.START
                    val disabling = step == SecurityStep.DISABLE
                    val needsCode = !starting && !(disabling && recentRecovery)
                    Text(when {
                        starting -> "Bestätige dein aktuelles Passwort, um die Einrichtung zu starten."
                        disabling && recentRecovery -> "Dein Wiederherstellungscode wurde bei der Anmeldung bestätigt. Gib zum Deaktivieren dein Passwort ein."
                        disabling -> "Bestätige die Deaktivierung mit deinem Passwort und einem gültigen Code."
                        else -> "Die bisherigen Wiederherstellungscodes werden ersetzt."
                    })
                    SecurityPassword(factorPassword, { factorPassword = it }, "Aktuelles Passwort", !busy)
                    if (!starting) FormTextField(code, { code = it.take(64) }, label = "Authenticator- oder Wiederherstellungscode",
                        singleLine = true, enabled = !busy, modifier = Modifier.fillMaxWidth())
                    Button(enabled = !busy && factorPassword.isNotEmpty() && (!needsCode || code.isNotBlank()), onClick = {
                        val action = if (starting) "start" else if (disabling) "disable" else "recover"
                        val payload = JSONObject().put("action", action).put("password", factorPassword)
                        if (!starting) payload.put("code", code.trim())
                        factorPassword = ""
                        code = ""
                        runRequest { api ->
                            val result = withContext(Dispatchers.IO) { api.changeTotp(payload) }
                            when {
                                starting -> { show(SecurityStep.SETUP); setup = result }
                                disabling -> {
                                    enrolled = false
                                    recentRecovery = false
                                    show(SecurityStep.STATUS)
                                    notice = "Zwei-Faktor-Anmeldung deaktiviert."
                                }
                                else -> showCodes(result)
                            }
                        }
                    }) { Text(if (starting) "Passwort bestätigen" else if (disabling) "Deaktivierung bestätigen" else "Codes erneuern") }
                    TextButton(enabled = !busy, onClick = { show(SecurityStep.STATUS) }) { Text("Abbrechen") }
                }
                SecurityStep.SETUP -> {
                    val enrollment = checkNotNull(setup)
                    val bitmap = remember(enrollment) {
                        val bytes = Base64.decode(enrollment.getString("qr_png"), Base64.DEFAULT)
                        BitmapFactory.decodeByteArray(bytes, 0, bytes.size)?.asImageBitmap()
                    }
                    Text("Scanne den QR-Code oder gib den Einrichtungsschlüssel in deiner Authenticator-App ein.")
                    bitmap?.let { Image(it, "QR-Code für die Authenticator-App", Modifier.size(176.dp)) }
                    SelectionContainer { Text(enrollment.getString("secret"), style = MaterialTheme.typography.bodyMedium) }
                    OutlinedButton(enabled = !busy, onClick = { copy("Einrichtungsschlüssel", enrollment.getString("secret")) }) {
                        Text("Einrichtungsschlüssel kopieren")
                    }
                    FormTextField(code, { code = it.filter { char -> char in '0'..'9' }.take(6) }, label = "6-stelliger Code",
                        modifier = Modifier.fillMaxWidth(), singleLine = true, enabled = !busy,
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number))
                    Button(enabled = !busy && code.length == 6, onClick = {
                        val payload = JSONObject().put("action", "confirm").put("setup_id", enrollment.getString("setup_id")).put("code", code)
                        code = ""
                        runRequest { api -> showCodes(withContext(Dispatchers.IO) { api.changeTotp(payload) }) }
                    }) { Text("Code bestätigen und aktivieren") }
                    TextButton(enabled = !busy, onClick = {
                        val payload = JSONObject().put("action", "cancel").put("setup_id", enrollment.getString("setup_id"))
                        runRequest { api ->
                            withContext(Dispatchers.IO) { api.changeTotp(payload) }
                            show(SecurityStep.STATUS)
                        }
                    }) { Text("Abbrechen") }
                }
                SecurityStep.RECOVERY_CODES -> {
                    Text("Wiederherstellungscodes sichern", style = MaterialTheme.typography.titleMedium)
                    Text("Bewahre die Codes getrennt vom Handy auf. Jeder Code funktioniert einmal. Diese Liste wird nur jetzt angezeigt.")
                    SelectionContainer { Text(recoveryCodes) }
                    OutlinedButton(onClick = { copy("Wiederherstellungscodes", recoveryCodes) }) { Text("Codes kopieren") }
                    Button(onClick = { show(SecurityStep.STATUS) }) { Text("Fertig") }
                }
            }
            error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
            notice?.let { Text(it, color = MaterialTheme.colorScheme.primary) }
            if (busy) LinearProgressIndicator(Modifier.fillMaxWidth())
            if (step == SecurityStep.STATUS) {
                HorizontalDivider()
                Text("Passwort ändern", style = MaterialTheme.typography.titleLarge)
                SecurityPassword(currentPassword, { currentPassword = it }, "Aktuelles Passwort", !busy)
                SecurityPassword(newPassword, { newPassword = it }, "Neues Passwort", !busy)
                SecurityPassword(confirmation, { confirmation = it }, "Neues Passwort bestätigen", !busy)
                Button(enabled = !busy && currentPassword.isNotEmpty() && newPassword.length >= 8 && confirmation.isNotEmpty(),
                    onClick = {
                        if (newPassword != confirmation) {
                            error = "Die neuen Passwörter stimmen nicht überein."
                        } else runRequest { api ->
                            withContext(Dispatchers.IO) { api.changePassword(currentPassword, newPassword, confirmation) }
                            currentPassword = ""
                            newPassword = ""
                            confirmation = ""
                            notice = "Passwort wurde geändert."
                        }
                    }) { Text("Passwort speichern") }
            }
        }
    }
}

@Composable
private fun SecurityPassword(value: String, change: (String) -> Unit, label: String, enabled: Boolean) {
    FormTextField(value, change, label = label, modifier = Modifier.fillMaxWidth(), singleLine = true,
        enabled = enabled, visualTransformation = PasswordVisualTransformation(), keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password))
}
