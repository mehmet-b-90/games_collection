package de.gamescollection.viewer

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import java.text.Collator
import java.util.Locale

internal fun List<Game>.recommendationMatches(genre: String, theme: String, platform: String, status: String): List<Game> {
    val collectionFilter = CollectionFilter(platform = platform, status = status)
    return filter { game -> collectionFilter.matches(game) && (genre.isEmpty() || genre in game.genres.orEmpty())
        && (theme.isEmpty() || theme in game.themes.orEmpty()) }
}

internal fun List<Game>.recommendAnother(previousId: Int?): Game? = filter { it.id != previousId }.randomOrNull()

@Composable
internal fun RecommendationDialog(
    games: List<Game>, busy: Boolean, genreMessage: String?,
    close: () -> Unit, openGame: (Game) -> Unit
) {
    var genre by rememberSaveable { mutableStateOf("") }
    var theme by rememberSaveable { mutableStateOf("") }
    var platform by rememberSaveable { mutableStateOf("") }
    var status by rememberSaveable { mutableStateOf("") }
    var suggestionId by rememberSaveable { mutableStateOf<Int?>(null) }
    val genreOptions = remember(games) {
        games.flatMap { it.genres.orEmpty() }.distinct().sortedWith(Collator.getInstance(Locale.GERMAN))
    }
    val themeOptions = remember(games) {
        games.flatMap { it.themes.orEmpty() }.distinct().sortedWith(Collator.getInstance(Locale.GERMAN))
    }
    val platforms = remember(games) {
        games.flatMap(Game::ownedPlatforms).distinct().sortedWith(Collator.getInstance(Locale.GERMAN))
    }
    val matches = remember(games, genre, theme, platform, status) { games.recommendationMatches(genre, theme, platform, status) }
    val suggestion = matches.firstOrNull { it.id == suggestionId }

    FullScreenDialog("Was soll ich spielen?", true, close) {
        Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(20.dp),
            horizontalAlignment = Alignment.CenterHorizontally) {
            Column(Modifier.widthIn(max = 480.dp).fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                ChoiceField("Genre", genre, listOf("") + genreOptions, Modifier.fillMaxWidth(),
                    enabled = genreOptions.isNotEmpty() || genre.isNotEmpty()) {
                    genre = it; suggestionId = null
                }
                ChoiceField("Thema", theme, listOf("") + themeOptions, Modifier.fillMaxWidth(),
                    enabled = themeOptions.isNotEmpty() || theme.isNotEmpty()) {
                    theme = it; suggestionId = null
                }
                ChoiceField("Besitzplattform", platform, listOf("") + platforms, Modifier.fillMaxWidth(),
                    enabled = platforms.isNotEmpty() || platform.isNotEmpty()) {
                    platform = it; suggestionId = null
                }
                ChoiceField("Spielstatus", status, listOf("") + GAME_STATUSES, Modifier.fillMaxWidth()) {
                    status = it; suggestionId = null
                }
                if (genreMessage != null) Text(genreMessage,
                    color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall,
                    modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite })
                if (matches.isEmpty()) Text(if (games.isEmpty()) "Deine Sammlung ist leer." else "Für diese Filter gibt es keine passenden Spiele.",
                    color = MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite })
                suggestion?.let { RecommendationCard(it) }
                Button(onClick = { suggestionId = matches.recommendAnother(suggestion?.id)?.id },
                    enabled = matches.size > (if (suggestion == null) 0 else 1), modifier = Modifier.fillMaxWidth()) {
                    Text(if (suggestion == null) "Spiel vorschlagen" else "Anderes Spiel")
                }
                if (suggestion != null) OutlinedButton(onClick = { openGame(suggestion) }, enabled = !busy,
                    modifier = Modifier.fillMaxWidth()) { Text("Spiel öffnen") }
            }
        }
    }
}

@Composable
private fun RecommendationCard(game: Game) {
    OutlinedCard(Modifier.fillMaxWidth().semantics { liveRegion = LiveRegionMode.Polite }) {
        Row(Modifier.fillMaxWidth().padding(12.dp), horizontalArrangement = Arrangement.spacedBy(12.dp),
            verticalAlignment = Alignment.CenterVertically) {
            Box(Modifier.size(72.dp, 96.dp).clip(RoundedCornerShape(8.dp))
                .background(MaterialTheme.colorScheme.surfaceVariant), contentAlignment = Alignment.Center) {
                Icon(NativeIcons.Gamepad, null, tint = MaterialTheme.colorScheme.onSurfaceVariant)
                GameCoverImage(game, null, Modifier.fillMaxSize())
            }
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                Text(game.title, style = MaterialTheme.typography.titleMedium)
                val info = game.genres.orEmpty().joinToString(" · ")
                if (info.isNotEmpty()) Text(info, style = MaterialTheme.typography.bodySmall)
                val themes = game.themes.orEmpty().joinToString(" · ")
                if (themes.isNotEmpty()) Text(themes, style = MaterialTheme.typography.bodySmall)
                val platforms = game.ownedPlatforms.joinToString(" · ")
                if (platforms.isNotEmpty()) Text(platforms, style = MaterialTheme.typography.bodySmall)
                Text(game.status, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
    }
}
