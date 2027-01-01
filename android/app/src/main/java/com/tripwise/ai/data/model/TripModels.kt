package com.tripwise.ai.data.model

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class TripPreferencesRequest(
    @SerialName("origin_city") val originCity: String,
    @SerialName("budget_amount") val budgetAmount: Double,
    @SerialName("budget_basis") val budgetBasis: String = "per_person",
    @SerialName("traveler_count") val travelerCount: Int = 1,
    @SerialName("duration_days") val durationDays: Int = 3,
    val interests: List<String> = emptyList(),
    @SerialName("transport_preferences") val transportPreferences: List<String> = listOf("train", "bus"),
    @SerialName("accommodation_preference") val accommodationPreference: String = "budget",
    @SerialName("crowd_preference") val crowdPreference: String = "moderate",
    @SerialName("travel_pace") val travelPace: String = "moderate",
    @SerialName("trip_type") val tripType: String = "friends"
)

@Serializable
data class RecommendationScore(
    @SerialName("total_score") val totalScore: Double = 0.0,
    @SerialName("budget_score") val budgetFit: Double = 0.0,
    @SerialName("interest_score") val interestMatch: Double = 0.0,
    @SerialName("seasonal_score") val seasonalSuitability: Double = 0.0,
    @SerialName("convenience_score") val convenience: Double = 0.0,
    @SerialName("crowd_score") val crowdAlignment: Double = 0.0
)

@Serializable
data class DestinationRecommendation(
    val destination: DestinationBrief,
    @SerialName("scores") val score: RecommendationScore? = null,
    @SerialName("estimated_cost_per_person_paise") val estimatedCostPerPersonPaise: Long,
    @SerialName("estimated_cost_display") val estimatedCostDisplay: String = "",
    @SerialName("match_reason") val matchReason: String,
    @SerialName("warnings") val warnings: List<String> = emptyList(),
    @SerialName("price_confidence") val priceConfidence: String = "estimated",
    @SerialName("data_freshness") val dataFreshness: String = "Estimated"
)

@Serializable
data class TripPreviewResponse(
    val recommendations: List<DestinationRecommendation> = emptyList(),
    @SerialName("total_candidates") val totalCandidatesEvaluated: Int = 0,
    @SerialName("filtered_out_reasons") val filteredOutReasons: Map<String, Int> = emptyMap(),
    @SerialName("demo_mode") val demoMode: Boolean = false
)

@Serializable
data class CostLineItem(
    val category: String,
    val label: String,
    @SerialName("amount_paise") val amountPaise: Long,
    @SerialName("amount_display") val amountDisplay: String = "",
    @SerialName("cost_basis") val costBasis: String = "per_person",
    val quantity: Int = 1,
    @SerialName("is_estimated") val isEstimated: Boolean = true,
    @SerialName("is_shared") val isShared: Boolean = false,
    val source: String? = null,
    val notes: String? = null
)

@Serializable
data class BudgetBreakdown(
    @SerialName("line_items") val lineItems: List<CostLineItem> = emptyList(),
    @SerialName("total_cost_paise") val totalCostPaise: Long,
    @SerialName("total_cost_display") val totalCostDisplay: String = "",
    @SerialName("per_person_cost_paise") val perPersonCostPaise: Long,
    @SerialName("per_person_cost_display") val perPersonCostDisplay: String = "",
    @SerialName("budget_limit_paise") val budgetLimitPaise: Long,
    @SerialName("budget_limit_display") val budgetLimitDisplay: String = "",
    @SerialName("remaining_paise") val remainingPaise: Long,
    @SerialName("remaining_display") val remainingDisplay: String = "",
    @SerialName("is_over_budget") val isOverBudget: Boolean = false,
    @SerialName("traveler_count") val travelerCount: Int = 1,
    @SerialName("missing_costs") val missingCosts: List<String> = emptyList(),
    val warnings: List<String> = emptyList(),
    @SerialName("demo_mode") val demoMode: Boolean = false
)
