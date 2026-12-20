package de.gamescollection.viewer

import androidx.compose.ui.text.LinkAnnotation
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import org.commonmark.node.BulletList
import org.commonmark.node.Heading
import org.commonmark.node.OrderedList
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class WhatsNewTest {
    @Test
    fun freshInstallIsRecordedWithoutShowingNotes() {
        assertEquals(WhatsNewLaunch.FRESH_INSTALL, whatsNewLaunch(false, 100, 100))
    }

    @Test
    fun updateFromAnOlderAppWithoutPreferencesLoadsNotes() {
        assertEquals(WhatsNewLaunch.READ_NOTES, whatsNewLaunch(false, 100, 200))
    }

    @Test
    fun acknowledgedVersionDoesNotShowAgain() {
        assertEquals(WhatsNewLaunch.SKIP, whatsNewLaunch(true, 100, 200))
    }

    @Test
    fun emptyNotesDoNotProduceADialog() {
        assertNull(parseWhatsNew("  \n"))
        assertNull(parseWhatsNew("<!-- Release-Hinweise hier eintragen -->"))
    }

    @Test
    fun headingsAndListTypesArePreserved() {
        val document = checkNotNull(parseWhatsNew("## Sammlung\n\n- DLCs\n- Genres\n\n3. Aktualisieren"))
        val heading = document.firstChild
        assertTrue(heading is Heading)
        assertTrue(heading.next is BulletList)
        assertEquals(3, (heading.next.next as OrderedList).markerStartNumber)
    }

    @Test
    fun inlineFormattingKeepsEmphasisAndClickableWebLinks() {
        val paragraph = checkNotNull(parseWhatsNew(
            "**Fett** *kursiv* [GitHub](https://github.com/) [lokaler Text](app:settings)"
        )).firstChild
        val text = buildAnnotatedString { appendMarkdownChildren(paragraph) { LinkAnnotation.Url(it) } }

        assertEquals("Fett kursiv GitHub lokaler Text", text.text)
        assertEquals(FontWeight.Bold, text.spanStyles[0].item.fontWeight)
        assertEquals(FontStyle.Italic, text.spanStyles[1].item.fontStyle)
        val link = text.getLinkAnnotations(0, text.length).single()
        assertEquals("https://github.com/", (link.item as LinkAnnotation.Url).url)
        assertEquals("GitHub", text.text.substring(link.start, link.end))
    }
}
