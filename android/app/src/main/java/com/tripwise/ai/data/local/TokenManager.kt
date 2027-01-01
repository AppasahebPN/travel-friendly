package com.tripwise.ai.data.local

import android.content.Context
import androidx.security.crypto.EncryptedSharedPreferences
import androidx.security.crypto.MasterKey
import com.tripwise.ai.data.model.TokenResponse
import java.security.SecureRandom

class TokenManager(context: Context) {
    internal val refreshLock = Any()
    private val prefs = EncryptedSharedPreferences.create(
        context, "tripwise_secure",
        MasterKey.Builder(context).setKeyScheme(MasterKey.KeyScheme.AES256_GCM).build(),
        EncryptedSharedPreferences.PrefKeyEncryptionScheme.AES256_SIV,
        EncryptedSharedPreferences.PrefValueEncryptionScheme.AES256_GCM
    )

    init {
        // Old sessions lack a trustworthy account ID. Require sign-in again.
        context.deleteSharedPreferences("tripwise_auth")
    }

    val accessToken get() = prefs.getString("access", null)
    val refreshToken get() = prefs.getString("refresh", null)
    val userEmail get() = prefs.getString("email", null)
    val userDisplayName get() = prefs.getString("name", null)
    val isLoggedIn get() = accessToken != null
    val owner get() = prefs.getString("owner", null) ?: "guest"
    val guestKey = prefs.getString("guestKey", null) ?: ByteArray(32).also {
        SecureRandom().nextBytes(it)
    }.joinToString("") { "%02x".format(it) }.also {
        check(prefs.edit().putString("guestKey", it).commit())
    }

    @Synchronized fun saveSession(token: TokenResponse) {
        check(prefs.edit().putString("owner", "user_${token.userId}")
            .putString("access", token.accessToken).putString("refresh", token.refreshToken)
            .putString("email", token.email).putString("name", token.displayName).commit())
    }

    @Synchronized fun clearSession() {
        check(prefs.edit().remove("owner").remove("access").remove("refresh")
            .remove("email").remove("name").commit())
    }
}
