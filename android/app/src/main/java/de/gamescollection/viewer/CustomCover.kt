package de.gamescollection.viewer

import android.content.Context
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Rect
import android.net.Uri
import android.util.Base64
import androidx.compose.material3.ColorScheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.core.graphics.createBitmap
import androidx.core.graphics.drawable.toBitmap
import coil.ImageLoader
import coil.compose.AsyncImage
import coil.imageLoader
import coil.request.CachePolicy
import coil.request.ImageRequest
import coil.request.SuccessResult
import coil.size.Scale
import java.io.ByteArrayOutputStream
import java.nio.ByteBuffer

// Bound the encoded image for drafts kept in Android's saved instance state.
internal suspend fun prepareJpeg(context: Context, uri: Uri, square: Boolean = false): String {
    val request = ImageRequest.Builder(context).data(uri).size(480).scale(Scale.FIT)
        .allowHardware(false).memoryCachePolicy(CachePolicy.DISABLED).diskCachePolicy(CachePolicy.DISABLED).build()
    val result = context.imageLoader.execute(request) as? SuccessResult ?: error("Ungültiges Bild.")
    val drawable = result.drawable
    val scale = minOf(1.0, 480.0 / maxOf(drawable.intrinsicWidth, drawable.intrinsicHeight))
    val decoded = drawable.toBitmap(
        (drawable.intrinsicWidth * scale).toInt().coerceAtLeast(1),
        (drawable.intrinsicHeight * scale).toInt().coerceAtLeast(1)
    )
    val bitmap = if (square) {
        val side = minOf(decoded.width, decoded.height)
        val size = minOf(side, 256)
        val left = (decoded.width - side) / 2
        val top = (decoded.height - side) / 2
        createBitmap(size, size).apply {
            Canvas(this).apply {
                drawColor(android.graphics.Color.WHITE)
                drawBitmap(decoded, Rect(left, top, left + side, top + side), Rect(0, 0, size, size),
                    Paint(Paint.FILTER_BITMAP_FLAG))
            }
        }
    } else decoded
    val output = ByteArrayOutputStream()
    for (quality in listOf(85, 70, 55, 40, 25)) {
        output.reset()
        check(bitmap.compress(Bitmap.CompressFormat.JPEG, quality, output))
        if (output.size() <= 48 * 1024) return Base64.encodeToString(output.toByteArray(), Base64.NO_WRAP)
    }
    error("Das Bild konnte nicht ausreichend verkleinert werden.")
}

private data class CoverAccess(val server: String, val loader: ImageLoader)
private val LocalCoverAccess = compositionLocalOf<CoverAccess?> { null }
private val coverPath = Regex("/api/games/[1-9][0-9]*/cover/[0-9a-f]{64}")

@Composable
internal fun CollectionTheme(client: ApiClient?, colors: ColorScheme, content: @Composable () -> Unit) {
    val context = LocalContext.current.applicationContext
    val access = remember(client, context) { client?.let { CoverAccess(it.server, it.coverLoader(context)) } }
    DisposableEffect(access) { onDispose { access?.loader?.shutdown() } }
    CompositionLocalProvider(LocalCoverAccess provides access) {
        MaterialTheme(colorScheme = colors, content = content)
    }
}

@Composable
internal fun GameCoverImage(game: Game, description: String?, modifier: Modifier = Modifier) {
    val editedCover = game.customCoverEdit
    if (!editedCover.isNullOrEmpty()) {
        JpegPreview(editedCover, description, modifier)
    } else if (editedCover == null && LocalCoverAccess.current != null && coverPath.matches(game.customCoverUrl)) {
        ServerImage(game.customCoverUrl, description, modifier)
    } else if (game.cover.isNotEmpty()) {
        AsyncImage(game.cover, description, modifier, contentScale = ContentScale.Crop)
    }
}

@Composable
internal fun JpegPreview(photo: String, description: String?, modifier: Modifier) {
    val context = LocalContext.current
    val bytes = remember(photo) { ByteBuffer.wrap(Base64.decode(photo, Base64.DEFAULT)) }
    val request = remember(context, bytes) {
        ImageRequest.Builder(context).data(bytes).memoryCachePolicy(CachePolicy.DISABLED)
            .diskCachePolicy(CachePolicy.DISABLED).build()
    }
    AsyncImage(request, description, modifier, contentScale = ContentScale.Crop)
}

@Composable
internal fun ServerImage(path: String, description: String?, modifier: Modifier) {
    val context = LocalContext.current
    val access = LocalCoverAccess.current ?: return
    val url = access.server.trimEnd('/') + path
    val request = remember(context, url) {
        ImageRequest.Builder(context).data(url).memoryCachePolicy(CachePolicy.DISABLED)
            .diskCachePolicy(CachePolicy.DISABLED).build()
    }
    AsyncImage(request, description, access.loader, modifier, contentScale = ContentScale.Crop)
}
