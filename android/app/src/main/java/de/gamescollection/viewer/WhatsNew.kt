package de.gamescollection.viewer

import android.content.Context
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.LinkAnnotation
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.TextLinkStyles
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextDecoration
import androidx.compose.ui.text.withLink
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.dp
import androidx.core.content.edit
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.commonmark.node.BlockQuote
import org.commonmark.node.Code
import org.commonmark.node.Emphasis
import org.commonmark.node.FencedCodeBlock
import org.commonmark.node.HardLineBreak
import org.commonmark.node.Heading
import org.commonmark.node.HtmlBlock
import org.commonmark.node.IndentedCodeBlock
import org.commonmark.node.Link
import org.commonmark.node.ListBlock
import org.commonmark.node.Node
import org.commonmark.node.OrderedList
import org.commonmark.node.Paragraph
import org.commonmark.node.SoftLineBreak
import org.commonmark.node.StrongEmphasis
import org.commonmark.node.Text as MarkdownText
import org.commonmark.node.ThematicBreak
import org.commonmark.parser.Parser
import java.io.IOException

internal enum class WhatsNewLaunch { SKIP, FRESH_INSTALL, READ_NOTES }

internal fun whatsNewLaunch(versionHandled: Boolean, firstInstallTime: Long, lastUpdateTime: Long): WhatsNewLaunch =
    when {
        versionHandled -> WhatsNewLaunch.SKIP
        firstInstallTime == lastUpdateTime -> WhatsNewLaunch.FRESH_INSTALL
        else -> WhatsNewLaunch.READ_NOTES
    }

private fun Node.children(): Sequence<Node> = generateSequence(firstChild) { it.next }

internal fun parseWhatsNew(markdown: String): Node? {
    val document = Parser.builder().build().parse(markdown)
    return document.takeIf { it.children().any { block -> block !is HtmlBlock } }
}

@Suppress("DEPRECATION")
@Composable
internal fun WhatsNewOnLaunch() {
    val context = LocalContext.current.applicationContext
    val version = BuildConfig.VERSION_NAME
    val preferences = remember(context) { context.getSharedPreferences("whats_new", Context.MODE_PRIVATE) }
    var notes by remember { mutableStateOf<Node?>(null) }

    LaunchedEffect(context) {
        notes = withContext(Dispatchers.IO) {
            val info = context.packageManager.getPackageInfo(context.packageName, 0)
            when (whatsNewLaunch(preferences.getBoolean(version, false), info.firstInstallTime, info.lastUpdateTime)) {
                WhatsNewLaunch.SKIP -> null
                WhatsNewLaunch.FRESH_INSTALL -> {
                    preferences.edit { putBoolean(version, true) }
                    null
                }
                WhatsNewLaunch.READ_NOTES -> try {
                    context.assets.open("whats-new/$version.md").bufferedReader().use { parseWhatsNew(it.readText()) }
                } catch (_: IOException) {
                    null
                }
            }
        }
    }

    notes?.let { document ->
        val close = {
            preferences.edit { putBoolean(version, true) }
            notes = null
        }
        AlertDialog(
            onDismissRequest = close,
            title = { Text("Neu in Version $version") },
            text = {
                Column(
                    Modifier.fillMaxWidth().verticalScroll(rememberScrollState()),
                    verticalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    document.children().forEach { MarkdownBlock(it) }
                }
            },
            confirmButton = { TextButton(onClick = close) { Text("Verstanden") } },
        )
    }
}

@Composable
private fun MarkdownBlock(node: Node) {
    when (node) {
        is Heading -> Text(
            markdownInline(node),
            style = if (node.level <= 2) MaterialTheme.typography.titleMedium else MaterialTheme.typography.titleSmall,
            fontWeight = FontWeight.Bold,
            modifier = Modifier.semantics { heading() },
        )
        is Paragraph -> Text(markdownInline(node))
        is ListBlock -> {
            val start = (node as? OrderedList)?.markerStartNumber
            Column(verticalArrangement = Arrangement.spacedBy(if (node.isTight) 4.dp else 8.dp)) {
                node.children().forEachIndexed { index, item ->
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Text(if (start == null) "•" else "${start + index}.")
                        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                            item.children().forEach { MarkdownBlock(it) }
                        }
                    }
                }
            }
        }
        is BlockQuote -> Column(Modifier.padding(start = 12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            node.children().forEach { MarkdownBlock(it) }
        }
        is ThematicBreak -> HorizontalDivider()
        is FencedCodeBlock -> Text(node.literal.trimEnd(), fontFamily = FontFamily.Monospace)
        is IndentedCodeBlock -> Text(node.literal.trimEnd(), fontFamily = FontFamily.Monospace)
    }
}

@Composable
private fun markdownInline(node: Node): AnnotatedString {
    val context = LocalContext.current
    val linkStyle = SpanStyle(color = MaterialTheme.colorScheme.primary, textDecoration = TextDecoration.Underline)
    return remember(node, context, linkStyle) {
        buildAnnotatedString {
            appendMarkdownChildren(node) { url ->
                LinkAnnotation.Url(url, TextLinkStyles(style = linkStyle)) { openBrowser(context, url) }
            }
        }
    }
}

internal fun AnnotatedString.Builder.appendMarkdownChildren(node: Node, browserLink: (String) -> LinkAnnotation.Url) {
    node.children().forEach { child ->
        when (child) {
            is MarkdownText -> append(child.literal)
            is StrongEmphasis -> withStyle(SpanStyle(fontWeight = FontWeight.Bold)) { appendMarkdownChildren(child, browserLink) }
            is Emphasis -> withStyle(SpanStyle(fontStyle = FontStyle.Italic)) { appendMarkdownChildren(child, browserLink) }
            is Code -> withStyle(SpanStyle(fontFamily = FontFamily.Monospace)) { append(child.literal) }
            is Link -> {
                val url = child.destination
                if (url.startsWith("https://") || url.startsWith("http://")) {
                    withLink(browserLink(url)) { appendMarkdownChildren(child, browserLink) }
                } else {
                    appendMarkdownChildren(child, browserLink)
                }
            }
            is SoftLineBreak -> append(' ')
            is HardLineBreak -> append('\n')
            else -> appendMarkdownChildren(child, browserLink)
        }
    }
}
