package com.tripwise.ai.data.remote

import com.tripwise.ai.BuildConfig
import kotlinx.serialization.json.Json
import okhttp3.Interceptor
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import com.tripwise.ai.data.local.TokenManager
import com.tripwise.ai.data.model.RefreshTokenRequest
import java.io.IOException
import retrofit2.Retrofit
import retrofit2.converter.kotlinx.serialization.asConverterFactory
import java.util.concurrent.TimeUnit

class NetworkClient(private val session: TokenManager, private val owner: String) {
    private val json = Json {
        ignoreUnknownKeys = true
        isLenient = true
        coerceInputValues = true
        encodeDefaults = true
    }

    private val authInterceptor = Interceptor { chain ->
        val request = synchronized(session) {
            if (owner != session.owner) throw IOException("Account changed")
            val builder = chain.request().newBuilder()
            if (owner == "guest") builder.header("X-Guest-Key", session.guestKey)
            else builder.header("Authorization", "Bearer ${session.accessToken}")
            builder.build()
        }
        chain.proceed(request)
    }

    private val okHttpClient = OkHttpClient.Builder()
        .followRedirects(false)
        .addInterceptor(authInterceptor)
        .authenticator { _, response ->
            if (response.priorResponse != null || owner == "guest" ||
                "/auth/" in response.request.url.encodedPath) return@authenticator null
            synchronized(session.refreshLock) {
                if (session.owner != owner) return@authenticator null
                if (response.request.header("Authorization") == "Bearer ${session.accessToken}") {
                    val refresh = session.refreshToken ?: return@authenticator null
                    val result = refreshApi.refreshTokens(RefreshTokenRequest(refresh)).execute()
                    val next = result.body() ?: run {
                        result.errorBody()?.close()
                        return@authenticator null
                    }
                    if ("user_${next.userId}" != owner) return@authenticator null
                    synchronized(session) {
                        if (session.owner != owner || session.refreshToken != refresh) return@authenticator null
                        session.saveSession(next)
                    }
                }
                synchronized(session) {
                    if (session.owner != owner) return@authenticator null
                    response.request.newBuilder().header("Authorization", "Bearer ${session.accessToken}").build()
                }
            }
        }
        .connectTimeout(15, TimeUnit.SECONDS)
        .readTimeout(20, TimeUnit.SECONDS)
        .writeTimeout(20, TimeUnit.SECONDS)
        .build()

    private val refreshApi: TripWiseApiService by lazy {
        Retrofit.Builder().baseUrl(BuildConfig.BACKEND_BASE_URL)
            .client(OkHttpClient.Builder().followRedirects(false).build())
            .addConverterFactory(json.asConverterFactory("application/json".toMediaType()))
            .build().create(TripWiseApiService::class.java)
    }

    val apiService: TripWiseApiService by lazy {
        val contentType = "application/json".toMediaType()
        Retrofit.Builder()
            .baseUrl(BuildConfig.BACKEND_BASE_URL)
            .client(okHttpClient)
            .addConverterFactory(json.asConverterFactory(contentType))
            .build()
            .create(TripWiseApiService::class.java)
    }
}
