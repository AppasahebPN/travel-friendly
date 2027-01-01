package com.tripwise.ai.data.remote

import com.tripwise.ai.data.model.*
import retrofit2.http.*

interface TripWiseApiService {

    @GET("health")
    suspend fun getHealth(): Map<String, String>

    @GET("config")
    suspend fun getConfig(): ConfigResponse

    // ── Auth & Profile ────────────────────────────────────────────────
    @POST("auth/register")
    suspend fun register(@Body request: AuthRegisterRequest): TokenResponse

    @POST("auth/login")
    suspend fun login(@Body request: AuthLoginRequest): TokenResponse

    @POST("auth/refresh")
    fun refreshTokens(@Body request: RefreshTokenRequest): retrofit2.Call<TokenResponse>

    @POST("auth/logout")
    suspend fun logout(@Body request: RefreshTokenRequest? = null)

    @GET("users/me")
    suspend fun getMyProfile(): UserProfile

    // ── Destinations ──────────────────────────────────────────────────
    @GET("destinations")
    suspend fun getDestinations(
        @Query("region") region: String? = null,
        @Query("state") state: String? = null,
        @Query("destination_type") destinationType: String? = null,
        @Query("interest") interest: String? = null,
        @Query("is_hidden_gem") isHiddenGem: Boolean? = null,
        @Query("search") search: String? = null,
        @Query("max_budget_per_day_paise") maxBudgetPerDayPaise: Long? = null,
        @Query("max_duration_days") maxDurationDays: Int? = null,
        @Query("season_month") seasonMonth: Int? = null,
        @Query("sort_by") sortBy: String? = null
    ): List<DestinationBrief>

    @GET("destinations/search")
    suspend fun searchDestinations(
        @Query("search") search: String? = null,
        @Query("region") region: String? = null,
        @Query("state") state: String? = null,
        @Query("destination_type") destinationType: String? = null,
        @Query("interest") interest: String? = null,
        @Query("is_hidden_gem") isHiddenGem: Boolean? = null,
        @Query("max_budget_per_day_paise") maxBudgetPerDayPaise: Long? = null,
        @Query("max_duration_days") maxDurationDays: Int? = null,
        @Query("season_month") seasonMonth: Int? = null,
        @Query("sort_by") sortBy: String = "name",
        @Query("limit") limit: Int = 60,
        @Query("offset") offset: Int = 0
    ): DestinationSearchResponse

    @GET("destinations/compare")
    suspend fun compareDestinations(
        @Query("ids") idsCsv: String
    ): DestinationCompareResponse

    @GET("destinations/{id}")
    suspend fun getDestinationDetail(
        @Path("id") destinationId: Int
    ): DestinationDetail

    @GET("destinations/{id}/attractions")
    suspend fun getDestinationAttractions(
        @Path("id") destinationId: Int
    ): List<Attraction>

    @GET("destinations/{id}/accommodations")
    suspend fun getDestinationAccommodations(
        @Path("id") destinationId: Int
    ): List<Accommodation>

    @GET("destinations/{id}/weather")
    suspend fun getDestinationWeather(
        @Path("id") destinationId: Int
    ): WeatherOut

    @GET("destinations/{id}/map")
    suspend fun getDestinationMap(
        @Path("id") destinationId: Int
    ): MapPayloadDto

    @GET("destinations/{id}/transport")
    suspend fun getTransportOptions(
        @Path("id") destinationId: Int,
        @Query("origin_city") originCity: String
    ): List<TransportOption>

    // ── Planning, AI & Sync ───────────────────────────────────────────
    @POST("trips/preview")
    suspend fun previewTrip(
        @Body preferences: TripPreferencesRequest
    ): TripPreviewResponse

    @POST("trips/generate")
    suspend fun generateItinerary(
        @Body request: GenerateItineraryRequest
    ): GeneratedItineraryOut

    @POST("trips/{id}/budget")
    suspend fun calculateBudget(
        @Path("id") destinationId: Int,
        @Body preferences: TripPreferencesRequest
    ): BudgetBreakdown

    @POST("trips/{id}/ai-ask")
    suspend fun askAiAssistant(
        @Path("id") destinationId: Int,
        @Body request: AIQuestionRequest
    ): AIQuestionResponse

    @POST("trips")
    suspend fun saveTrip(
        @Body trip: TripSavePayload
    ): SavedTrip

    @GET("trips")
    suspend fun getSavedTrips(): List<SavedTrip>

    @POST("trips/sync")
    suspend fun syncTripsBatch(
        @Body batch: TripSyncBatchRequest
    ): TripSyncBatchResponse

    @POST("trips/{id}/share")
    suspend fun shareTrip(@Path("id") tripId: Int): TripShareResponse

    @GET("trips/{id}/expenses")
    suspend fun getTripExpenses(
        @Path("id") tripId: Int
    ): ExpenseSummaryResponse

    @POST("trips/{id}/expenses")
    suspend fun addExpense(
        @Path("id") tripId: Int,
        @Body request: TripExpenseCreateRequest
    ): TripExpenseDto

    @DELETE("trips/{id}/expenses/{expenseId}")
    suspend fun deleteExpense(
        @Path("id") tripId: Int,
        @Path("expenseId") expenseId: Int
    )

    @POST("trips/{id}/checklists")
    suspend fun addChecklistItem(
        @Path("id") tripId: Int,
        @Body request: ChecklistCreateRequest
    ): ChecklistItemDto

    @POST("booking-clicks")
    suspend fun recordBookingClick(
        @Body clickData: Map<String, String>
    ): Map<String, String>
}
