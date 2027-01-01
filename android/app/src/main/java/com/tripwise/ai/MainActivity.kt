package com.tripwise.ai

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.ui.Modifier
import androidx.navigation.compose.rememberNavController
import com.tripwise.ai.navigation.TripWiseNavGraph
import com.tripwise.ai.theme.TripWiseTheme

class MainActivity : ComponentActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        val app = application as TripWiseApplication

        setContent {
            val repository = app.repository
            androidx.compose.runtime.key(repository) {
                TripWiseTheme {
                    Surface(
                        modifier = Modifier.fillMaxSize(),
                        color = MaterialTheme.colorScheme.background
                    ) {
                        val navController = rememberNavController()
                        TripWiseNavGraph(
                            navController = navController,
                            repository = repository
                        )
                    }
                }
            }
        }
    }
}
