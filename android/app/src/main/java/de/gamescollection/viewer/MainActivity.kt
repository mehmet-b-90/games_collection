package de.gamescollection.viewer

import android.content.Intent
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.viewmodel.compose.viewModel

class MainActivity : ComponentActivity() {
    private var friendRequestAccount by mutableStateOf<String?>(null)

    private fun readFriendRequestIntent(intent: Intent) {
        friendRequestAccount = intent.getStringExtra(OPEN_FRIEND_REQUESTS)
        intent.removeExtra(OPEN_FRIEND_REQUESTS)
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        readFriendRequestIntent(intent)
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        readFriendRequestIntent(intent)
        enableEdgeToEdge()
        setContent {
            val model: CollectionViewModel = viewModel()
            CollectionApp(model, friendRequestAccount) { friendRequestAccount = null }
        }
    }
}
