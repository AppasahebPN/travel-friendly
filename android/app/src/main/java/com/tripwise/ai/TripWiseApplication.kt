package com.tripwise.ai

import android.app.Application
import com.tripwise.ai.data.local.AppDatabase
import com.tripwise.ai.data.local.TokenManager
import com.tripwise.ai.data.remote.NetworkClient
import com.tripwise.ai.data.repository.TripRepository

class TripWiseApplication : Application() {

    private val current = androidx.compose.runtime.mutableStateOf<TripRepository?>(null)
    val repository get() = checkNotNull(current.value)

    lateinit var tokenManager: TokenManager
        private set

    override fun onCreate() {
        super.onCreate()
        tokenManager = TokenManager(this)
        changeOwner()
    }

    fun changeOwner() {
        val owner = tokenManager.owner
        val db = AppDatabase.getDatabase(this, owner)
        val api = NetworkClient(tokenManager, owner).apiService
        current.value = TripRepository(api, db, tokenManager, this)
        com.tripwise.ai.data.sync.TripSyncWorker.enqueue(this, owner)
    }
}
