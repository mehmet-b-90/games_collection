package de.gamescollection.viewer

import android.Manifest
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import androidx.core.content.edit

internal const val OPEN_FRIEND_REQUESTS = "de.gamescollection.viewer.OPEN_FRIEND_REQUESTS"

internal class FriendNotifications(private val context: Context) {
    private val manager = context.getSystemService(NotificationManager::class.java)
    private val preferences = context.getSharedPreferences("friend_notifications", Context.MODE_PRIVATE)

    fun update(account: String, requests: Set<String>) {
        val notified = preferences.getStringSet(account, emptySet()).orEmpty()
        val remaining = notified.intersect(requests)
        val newCount = (requests - notified).size
        if (remaining != notified || requests.isEmpty()) clear(account)

        val delivered = newCount > 0 && post(account, newCount)
        val next = if (delivered) requests else remaining
        if (next != notified) preferences.edit {
            if (next.isEmpty()) remove(account) else putStringSet(account, next)
        }
    }

    private fun post(account: String, count: Int): Boolean {
        manager.createNotificationChannel(NotificationChannel(CHANNEL, "Freundschaftsanfragen",
            NotificationManager.IMPORTANCE_DEFAULT))
        if (Build.VERSION.SDK_INT >= 33 && context.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS)
            != PackageManager.PERMISSION_GRANTED) return false
        if (!manager.areNotificationsEnabled() ||
            manager.getNotificationChannel(CHANNEL)?.importance == NotificationManager.IMPORTANCE_NONE) return false

        val openFriends = Intent(context, MainActivity::class.java)
            .putExtra(OPEN_FRIEND_REQUESTS, account)
            .addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP or Intent.FLAG_ACTIVITY_SINGLE_TOP)
        val intent = PendingIntent.getActivity(context, NOTIFICATION_ID, openFriends,
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
        val title = if (count == 1) "Neue Freundschaftsanfrage" else "$count neue Freundschaftsanfragen"
        return try {
            manager.notify(account, NOTIFICATION_ID, Notification.Builder(context, CHANNEL)
                .setSmallIcon(R.drawable.ic_launcher_monochrome)
                .setContentTitle(title)
                .setContentText("Öffne Freunde und Anfragen in Games Collection.")
                .setVisibility(Notification.VISIBILITY_PRIVATE)
                .setContentIntent(intent)
                .setAutoCancel(true)
                .build())
            true
        } catch (_: SecurityException) {
            false
        }
    }

    fun clear(account: String) = manager.cancel(account, NOTIFICATION_ID)

    private companion object {
        const val CHANNEL = "friend_requests"
        const val NOTIFICATION_ID = 2
    }
}
