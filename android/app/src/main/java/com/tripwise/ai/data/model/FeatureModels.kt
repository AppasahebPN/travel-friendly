package com.tripwise.ai.data.model

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

// ── Authentication & Profile ──────────────────────────────────────────

@Serializable
data class AuthRegisterRequest(
    val email: String,
    val password: String,
    @SerialName("display_name") val displayName: String = "Traveler"
)

@Serializable
data class AuthLoginRequest(
    val email: String,
    val password: String
)

@Serializable
data class RefreshTokenRequest(
    @SerialName("refresh_token") val refreshToken: String
)

@Serializable
data class TokenResponse(
    @SerialName("access_token") val accessToken: String,
    @SerialName("refresh_token") val refreshToken: String? = null,
    @SerialName("expires_in") val expiresIn: Int = 3600,
    @SerialName("token_type") val tokenType: String = "bearer",
    @SerialName("user_id") val userId: Int,
    val email: String = "",
    @SerialName("display_name") val displayName: String
)

@Serializable
data class UserProfile(
    val id: Int,
    val email: String,
    @SerialName("display_name") val displayName: String,
    @SerialName("preferred_language") val preferredLanguage: String = "en",
    @SerialName("home_city") val homeCity: String? = null,
    @SerialName("preferred_budget_basis") val preferredBudgetBasis: String = "per_person",
    @SerialName("preferred_pace") val preferredPace: String = "moderate",
    @SerialName("preferred_interests") val preferredInterests: List<String>? = null
)

// ── Search / Comparison / Map ─────────────────────────────────────────

@Serializable
data class DestinationSearchResponse(
    val items: List<DestinationBrief> = emptyList(),
    val total: Int = 0,
    val limit: Int = 20,
    val offset: Int = 0
)

@Serializable
data class DestinationCompareResponse(
    val destinations: List<DestinationDetail> = emptyList(),
    val count: Int = 0
)

@Serializable
data class MapMarkerDto(
    val id: Int = 0,
    val name: String,
    val type: String = "attraction",
    val latitude: Double,
    val longitude: Double,
    @SerialName("osm_url") val osmUrl: String = "",
    @SerialName("directions_url") val directionsUrl: String? = null,
    @SerialName("distance_from_center_km") val distanceFromCenterKm: Double = 0.0
)

@Serializable
data class MapPayloadDto(
    @SerialName("destination_name") val destinationName: String,
    @SerialName("center_latitude") val centerLatitude: Double,
    @SerialName("center_longitude") val centerLongitude: Double,
    @SerialName("osm_url") val osmUrl: String = "",
    val markers: List<MapMarkerDto> = emptyList(),
    val attribution: String = "© OpenStreetMap contributors"
)

// ── Expenses & Checklists ─────────────────────────────────────────────

@Serializable
data class TripExpenseCreateRequest(
    val category: String,
    val title: String,
    @SerialName("amount_paise") val amountPaise: Long,
    @SerialName("paid_by") val paidBy: String = "Self",
    @SerialName("split_among_count") val splitAmongCount: Int = 1,
    @SerialName("is_shared") val isShared: Boolean = true,
    val notes: String? = null
)

@Serializable
data class TripExpenseDto(
    val id: Int = 0,
    @SerialName("trip_id") val tripId: Int = 0,
    val category: String,
    val title: String,
    @SerialName("amount_paise") val amountPaise: Long,
    @SerialName("paid_by") val paidBy: String = "Self",
    @SerialName("split_among_count") val splitAmongCount: Int = 1,
    @SerialName("is_shared") val isShared: Boolean = true,
    val notes: String? = null,
    @SerialName("incurred_at") val incurredAt: String? = null
)

@Serializable
data class ExpenseComparisonDto(
    @SerialName("estimated_total_paise") val estimatedTotalPaise: Long = 0,
    @SerialName("actual_total_paise") val actualTotalPaise: Long = 0,
    @SerialName("variance_paise") val variancePaise: Long = 0,
    @SerialName("is_over_estimate") val isOverEstimate: Boolean = false,
    @SerialName("estimated_per_person_paise") val estimatedPerPersonPaise: Long = 0,
    @SerialName("actual_per_person_paise") val actualPerPersonPaise: Long = 0,
    @SerialName("by_category_paise") val byCategoryPaise: Map<String, Long> = emptyMap()
)

@Serializable
data class GroupSettlementDto(
    @SerialName("total_group_spend_paise") val totalGroupSpendPaise: Long = 0,
    @SerialName("paid_by_person_paise") val paidByPersonPaise: Map<String, Long> = emptyMap(),
    @SerialName("balances_paise") val balancesPaise: Map<String, Long> = emptyMap()
)

@Serializable
data class ExpenseSummaryResponse(
    val comparison: ExpenseComparisonDto = ExpenseComparisonDto(),
    val settlement: GroupSettlementDto = GroupSettlementDto(),
    val expenses: List<TripExpenseDto> = emptyList()
)

@Serializable
data class ChecklistCreateRequest(
    val title: String,
    @SerialName("checklist_type") val checklistType: String = "packing",
    val category: String = "general"
)

@Serializable
data class ChecklistItemDto(
    val id: Int = 0,
    @SerialName("trip_id") val tripId: Int = 0,
    @SerialName("checklist_type") val checklistType: String = "packing",
    val title: String,
    val category: String = "general",
    @SerialName("is_checked") val isChecked: Boolean = false
)

// ── AI Assistant ──────────────────────────────────────────────────────

@Serializable
data class AIQuestionRequest(
    val question: String,
    @SerialName("origin_city") val originCity: String = "New Delhi",
    @SerialName("duration_days") val durationDays: Int = 3,
    @SerialName("budget_amount") val budgetAmount: Double = 15000.0,
    @SerialName("budget_basis") val budgetBasis: String = "per_person",
    @SerialName("traveler_count") val travelerCount: Int = 1
)

@Serializable
data class AIQuestionResponse(
    val question: String,
    val answer: String,
    @SerialName("key_points") val keyPoints: List<String> = emptyList(),
    @SerialName("budget_disclaimer") val budgetDisclaimer: String = "",
    @SerialName("provider_used") val providerUsed: String = "",
    @SerialName("fallback_used") val fallbackUsed: Boolean = false
)

// ── Offline Sync & Sharing ────────────────────────────────────────────

@Serializable
data class TripSavePayload(
    val title: String,
    @SerialName("origin_name") val originName: String,
    @SerialName("destination_id") val destinationId: Int,
    @SerialName("duration_days") val durationDays: Int,
    @SerialName("traveler_count") val travelerCount: Int,
    @SerialName("budget_amount_paise") val budgetAmountPaise: Long,
    @SerialName("budget_basis") val budgetBasis: String,
    val pace: String = "moderate",
    val status: String = "saved",
    @SerialName("client_trip_id") val clientTripId: String? = null
)

@Serializable
data class TripSyncOperationDto(
    @SerialName("client_trip_id") val clientTripId: String,
    val operation: String = "upsert",
    @SerialName("trip_id") val tripId: Int? = null,
    @SerialName("expected_sync_version") val expectedSyncVersion: Int? = null,
    val payload: TripSavePayload? = null
)

@Serializable
data class TripSyncBatchRequest(
    val operations: List<TripSyncOperationDto>
)

@Serializable
data class TripSyncItemResult(
    @SerialName("client_trip_id") val clientTripId: String,
    val status: String,
    val trip: SyncedTrip? = null
)

@Serializable
data class SyncedTrip(
    val id: Int,
    @SerialName("sync_version") val syncVersion: Int
)

@Serializable
data class TripSyncBatchResponse(
    val results: List<TripSyncItemResult> = emptyList()
)

@Serializable
data class TripShareResponse(
    @SerialName("trip_id") val tripId: Int,
    @SerialName("share_token") val shareToken: String,
    @SerialName("is_shared") val isShared: Boolean
)
