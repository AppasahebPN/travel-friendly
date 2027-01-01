package com.tripwise.ai.data.repository

import android.content.Context
import androidx.room.withTransaction
import com.tripwise.ai.data.local.*
import com.tripwise.ai.data.model.*
import com.tripwise.ai.data.remote.TripWiseApiService
import com.tripwise.ai.data.sync.TripSyncWorker
import kotlinx.coroutines.flow.Flow
import kotlinx.serialization.encodeToString
import kotlinx.serialization.json.Json

class TripRepository(
    private val api: TripWiseApiService,
    private val database: AppDatabase,
    private val tokenManager: TokenManager? = null,
    private val appContext: Context? = null
) {
    private val owner = tokenManager?.owner ?: "guest"
    private fun changedOwner() {
        (appContext as? com.tripwise.ai.TripWiseApplication)?.changeOwner()
    }
    private val dao = database.tripDao()
    private val json = Json { ignoreUnknownKeys = true }

    // ── Auth ──────────────────────────────────────────────────────────

    val isLoggedIn: Boolean
        get() = tokenManager?.isLoggedIn == true

    val currentUserDisplayName: String?
        get() = tokenManager?.userDisplayName

    val currentUserEmail: String?
        get() = tokenManager?.userEmail

    suspend fun register(email: String, password: String, displayName: String): Result<TokenResponse> {
        return runCatching {
            val resp = api.register(AuthRegisterRequest(email, password, displayName))
            tokenManager?.saveSession(resp)
            changedOwner()
            resp
        }
    }

    suspend fun login(email: String, password: String): Result<TokenResponse> {
        return runCatching {
            val resp = api.login(AuthLoginRequest(email, password))
            tokenManager?.saveSession(resp)
            changedOwner()
            resp
        }
    }

    suspend fun logout() {
        runCatching {
            val refresh = tokenManager?.refreshToken
            api.logout(if (refresh != null) RefreshTokenRequest(refresh) else null)
        }
        tokenManager?.clearSession()
        changedOwner()
    }

    // ── Destinations (with offline Room cache fallback) ───────────────

    suspend fun getDestinations(
        region: String? = null,
        state: String? = null,
        destinationType: String? = null,
        interest: String? = null,
        isHiddenGem: Boolean? = null,
        search: String? = null,
        maxBudgetPerDayPaise: Long? = null,
        maxDurationDays: Int? = null,
        seasonMonth: Int? = null,
        sortBy: String? = null
    ): Result<List<DestinationBrief>> {
        return runCatching {
            val remote = api.getDestinations(
                region = region,
                state = state,
                destinationType = destinationType,
                interest = interest,
                isHiddenGem = isHiddenGem,
                search = search,
                maxBudgetPerDayPaise = maxBudgetPerDayPaise,
                maxDurationDays = maxDurationDays,
                seasonMonth = seasonMonth,
                sortBy = sortBy
            )
            val isUnfiltered = region == null && state == null && destinationType == null &&
                interest == null && search == null && isHiddenGem == null &&
                maxBudgetPerDayPaise == null && maxDurationDays == null && seasonMonth == null
            if (isUnfiltered) {
                dao.insertDestinations(
                    remote.map { d ->
                        CachedDestinationEntity(
                            id = d.id,
                            name = d.name,
                            state = d.state,
                            region = d.region,
                            destinationType = d.destinationType,
                            description = d.description,
                            averageDays = d.averageRecommendedDays,
                            isHiddenGem = d.isHiddenGem,
                            tagsJson = json.encodeToString(d.tags),
                            latitude = d.latitude,
                            longitude = d.longitude,
                            dailyBudgetPaise = d.averageDailyBudgetPaise,
                            difficultyLevel = d.difficultyLevel
                        )
                    }
                )
            }
            remote
        }.recoverCatching { err ->
            val cached = dao.getAllCachedDestinations()
            if (cached.isEmpty()) throw err
            cached
                .filter { isHiddenGem == null || it.isHiddenGem == isHiddenGem }
                .filter { region == null || (it.region ?: "").contains(region, ignoreCase = true) }
                .filter { state == null || it.state.contains(state, ignoreCase = true) }
                .filter { destinationType == null || it.destinationType.equals(destinationType, ignoreCase = true) }
                .filter { maxBudgetPerDayPaise == null || it.dailyBudgetPaise <= maxBudgetPerDayPaise }
                .filter { maxDurationDays == null || it.averageDays <= maxDurationDays }
                .filter {
                    search == null ||
                        it.name.contains(search, ignoreCase = true) ||
                        it.state.contains(search, ignoreCase = true) ||
                        (it.region ?: "").contains(search, ignoreCase = true)
                }
                .map { c ->
                    DestinationBrief(
                        id = c.id,
                        name = c.name,
                        slug = c.name.lowercase().replace(" ", "-"),
                        state = c.state,
                        region = c.region,
                        description = c.description,
                        latitude = c.latitude,
                        longitude = c.longitude,
                        destinationType = c.destinationType,
                        difficultyLevel = c.difficultyLevel,
                        averageDailyBudgetPaise = c.dailyBudgetPaise,
                        averageRecommendedDays = c.averageDays,
                        isHiddenGem = c.isHiddenGem,
                        tags = runCatching { json.decodeFromString<List<String>>(c.tagsJson) }.getOrDefault(emptyList())
                    )
                }
                .filter {
                    interest == null || it.tags.any { tag -> tag.equals(interest, ignoreCase = true) }
                }
        }
    }

    suspend fun searchDestinations(
        search: String? = null,
        region: String? = null,
        state: String? = null,
        destinationType: String? = null,
        interest: String? = null,
        isHiddenGem: Boolean? = null,
        maxBudgetPerDayPaise: Long? = null,
        maxDurationDays: Int? = null,
        seasonMonth: Int? = null,
        sortBy: String = "name"
    ): Result<DestinationSearchResponse> {
        return runCatching {
            api.searchDestinations(
                search = search,
                region = region,
                state = state,
                destinationType = destinationType,
                interest = interest,
                isHiddenGem = isHiddenGem,
                maxBudgetPerDayPaise = maxBudgetPerDayPaise,
                maxDurationDays = maxDurationDays,
                seasonMonth = seasonMonth,
                sortBy = sortBy
            )
        }.recoverCatching { err ->
            val fallback = getDestinations(
                region = region,
                state = state,
                destinationType = destinationType,
                interest = interest,
                isHiddenGem = isHiddenGem,
                search = search,
                maxBudgetPerDayPaise = maxBudgetPerDayPaise,
                maxDurationDays = maxDurationDays,
                seasonMonth = seasonMonth,
                sortBy = sortBy
            ).getOrElse { throw err }
            DestinationSearchResponse(items = fallback, total = fallback.size, limit = fallback.size, offset = 0)
        }
    }

    suspend fun compareDestinations(ids: List<Int>): Result<DestinationCompareResponse> {
        return runCatching {
            api.compareDestinations(ids.distinct().take(3).joinToString(","))
        }
    }

    suspend fun getDestinationDetail(id: Int): Result<DestinationDetail> {
        return runCatching {
            val detail = api.getDestinationDetail(id)
            if (detail.attractions.isNotEmpty()) {
                dao.insertAttractions(
                    detail.attractions.map { a ->
                        CachedAttractionEntity(
                            id = a.id,
                            destinationId = id,
                            name = a.name,
                            category = a.category,
                            description = a.description,
                            latitude = a.latitude,
                            longitude = a.longitude,
                            durationMinutes = a.typicalVisitDurationMinutes
                        )
                    }
                )
            }
            detail
        }
    }

    suspend fun getDestinationMap(id: Int): Result<MapPayloadDto> {
        return runCatching { api.getDestinationMap(id) }
    }

    suspend fun previewTrip(preferences: TripPreferencesRequest): Result<TripPreviewResponse> {
        return runCatching { api.previewTrip(preferences) }
    }

    suspend fun generateItinerary(request: GenerateItineraryRequest): Result<GeneratedItineraryOut> {
        return runCatching { api.generateItinerary(request) }
    }

    suspend fun getBudgetBreakdown(destinationId: Int, preferences: TripPreferencesRequest): Result<BudgetBreakdown> {
        return runCatching { api.calculateBudget(destinationId, preferences) }
    }

    suspend fun getTransportOptions(destinationId: Int, originCity: String): Result<List<TransportOption>> {
        return runCatching { api.getTransportOptions(destinationId, originCity) }
    }

    suspend fun getDestinationWeather(destinationId: Int): Result<WeatherOut> {
        return runCatching { api.getDestinationWeather(destinationId) }
    }

    suspend fun askAiAssistant(destinationId: Int, request: AIQuestionRequest): Result<AIQuestionResponse> {
        return runCatching { api.askAiAssistant(destinationId, request) }
    }

    suspend fun getConfig(): Result<ConfigResponse> {
        return runCatching { api.getConfig() }
    }

    // ── Local Cache Management ────────────────────────────────────────

    suspend fun getCachedDestinationCount(): Int = dao.getCachedDestinationCount()

    suspend fun clearOfflineCache() {
        dao.clearCachedDestinations()
        dao.clearCachedAttractions()
    }

    // ── Local Saved Trips + Offline Background Sync ───────────────────

    fun getAllSavedTrips(): Flow<List<SavedTripEntity>> = dao.getAllSavedTrips()

    suspend fun getLatestTripForDestination(destinationId: Int): SavedTripEntity? =
        dao.getLatestTripForDestination(destinationId)

    suspend fun saveTripLocally(trip: SavedTripEntity): Long {
        val localId = database.withTransaction {
            dao.clearSyncOp(trip.clientTripId)
            val localId = dao.insertTrip(trip)
            val payload = TripSavePayload(
                title = trip.title,
                originName = trip.originName,
                destinationId = trip.destinationId,
                durationDays = trip.durationDays,
                travelerCount = trip.travelerCount,
                budgetAmountPaise = trip.budgetAmountPaise,
                budgetBasis = trip.budgetBasis,
                pace = trip.pace,
                status = trip.status,
                clientTripId = trip.clientTripId
            )
            dao.enqueueSyncOp(
                PendingSyncEntity(
                    clientTripId = trip.clientTripId,
                    operation = "upsert",
                    serverTripId = trip.serverTripId,
                    payloadJson = json.encodeToString(payload)
                )
            )
            localId
        }
        appContext?.let { TripSyncWorker.enqueue(it, owner) }
        return localId
    }

    suspend fun deleteTripLocally(tripId: Long) {
        database.withTransaction {
            val existing = dao.getTripById(tripId) ?: return@withTransaction
            dao.clearSyncOp(existing.clientTripId)
            dao.deleteTripById(tripId)
            if (existing.serverTripId != null) {
                dao.enqueueSyncOp(PendingSyncEntity(
                    clientTripId = existing.clientTripId,
                    operation = "delete",
                    serverTripId = existing.serverTripId,
                    payloadJson = "{}"
                ))
            }
        }
        appContext?.let { TripSyncWorker.enqueue(it, owner) }
    }

    // ── Expense Tracker (Room offline-first + Backend API sync) ───────

    fun getLocalExpenses(tripLocalId: Long): Flow<List<LocalExpenseEntity>> =
        dao.getExpensesForTrip(tripLocalId)

    suspend fun addExpenseOfflineFirst(
        tripLocalId: Long,
        serverTripId: Int?,
        expense: LocalExpenseEntity
    ): Long {
        val localId = dao.insertExpense(expense.copy(tripLocalId = tripLocalId, syncStatus = "pending"))
        if (serverTripId != null) {
            runCatching {
                val remote = api.addExpense(
                    tripId = serverTripId,
                    request = TripExpenseCreateRequest(
                        category = expense.category,
                        title = expense.title,
                        amountPaise = expense.amountPaise,
                        paidBy = expense.paidBy,
                        splitAmongCount = expense.splitAmongCount,
                        isShared = expense.isShared
                    )
                )
                dao.updateExpense(
                    expense.copy(
                        id = localId,
                        tripLocalId = tripLocalId,
                        serverExpenseId = remote.id,
                        syncStatus = "synced"
                    )
                )
            }
        }
        return localId
    }

    suspend fun updateLocalExpense(expense: LocalExpenseEntity) {
        dao.updateExpense(expense)
    }

    suspend fun deleteExpenseOfflineFirst(expense: LocalExpenseEntity, serverTripId: Int?) {
        dao.deleteExpense(expense.id)
        if (serverTripId != null && expense.serverExpenseId != null) {
            runCatching { api.deleteExpense(serverTripId, expense.serverExpenseId) }
        }
    }

    suspend fun getRemoteExpenseSummary(serverTripId: Int): Result<ExpenseSummaryResponse> {
        return runCatching { api.getTripExpenses(serverTripId) }
    }

    suspend fun syncPendingExpensesForTrip(tripLocalId: Long, serverTripId: Int): Int {
        val pending = dao.getPendingExpenses().filter { it.tripLocalId == tripLocalId }
        var syncedCount = 0
        for (item in pending) {
            val res = runCatching {
                api.addExpense(
                    tripId = serverTripId,
                    request = TripExpenseCreateRequest(
                        category = item.category,
                        title = item.title,
                        amountPaise = item.amountPaise,
                        paidBy = item.paidBy,
                        splitAmongCount = item.splitAmongCount,
                        isShared = item.isShared
                    )
                )
            }.getOrNull()
            if (res != null) {
                dao.updateExpense(item.copy(serverExpenseId = res.id, syncStatus = "synced"))
                syncedCount++
            }
        }
        return syncedCount
    }

    // ── Local Packing & Preparation Checklists ────────────────────────

    fun getLocalChecklist(tripLocalId: Long): Flow<List<LocalChecklistEntity>> =
        dao.getChecklistForTrip(tripLocalId)

    suspend fun addLocalChecklistItem(item: LocalChecklistEntity): Long = dao.insertChecklistItem(item)

    suspend fun toggleLocalChecklistItem(itemId: Long, isChecked: Boolean) =
        dao.toggleChecklistItem(itemId, isChecked)

    suspend fun deleteLocalChecklistItem(itemId: Long) = dao.deleteChecklistItem(itemId)

    suspend fun recordBookingClick(provider: String, destinationUrl: String) {
        runCatching {
            api.recordBookingClick(mapOf("provider" to provider, "destination_url" to destinationUrl))
        }
    }
}
