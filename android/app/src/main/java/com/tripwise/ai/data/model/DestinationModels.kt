package com.tripwise.ai.data.model

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class BestMonthsDto(
    val months: List<Int> = emptyList()
)

@Serializable
data class SeasonalConditionDto(
    val month: Int,
    @SerialName("weather_summary") val weatherSummary: String = "",
    @SerialName("crowd_level") val crowdLevel: String = "unknown",
    @SerialName("crowd_evidence") val crowdEvidence: String = "unknown",
    @SerialName("accessibility_status") val accessibilityStatus: String = "accessible",
    @SerialName("risk_notes") val riskNotes: String? = null,
    @SerialName("source_url") val sourceUrl: String? = null
)

@Serializable
data class DestinationBrief(
    val id: Int,
    val name: String,
    val slug: String,
    val state: String,
    val region: String? = null,
    val description: String,
    val latitude: Double,
    val longitude: Double,
    @SerialName("destination_type") val destinationType: String,
    @SerialName("difficulty_level") val difficultyLevel: String = "easy",
    @SerialName("average_daily_budget_paise") val averageDailyBudgetPaise: Long = 200000L,
    @SerialName("best_months") val bestMonths: BestMonthsDto? = null,
    @SerialName("average_recommended_days") val averageRecommendedDays: Int = 3,
    val tags: List<String> = emptyList(),
    @SerialName("image_url") val imageUrl: String? = null,
    @SerialName("is_hidden_gem") val isHiddenGem: Boolean = false
)

@Serializable
data class AttractionFee(
    val id: Int = 0,
    @SerialName("fee_type") val feeType: String,
    @SerialName("amount_paise") val amountPaise: Long,
    @SerialName("amount_display") val amountDisplay: String = "",
    val currency: String = "INR",
    @SerialName("applicable_group") val applicableGroup: String = "indian_adult",
    @SerialName("verification_status") val verificationStatus: String = "estimated",
    @SerialName("source_url") val sourceUrl: String? = null
)

@Serializable
data class Attraction(
    val id: Int,
    val name: String,
    val description: String,
    val category: String,
    val latitude: Double,
    val longitude: Double,
    @SerialName("typical_visit_duration_minutes") val typicalVisitDurationMinutes: Int = 90,
    @SerialName("permit_required") val permitRequired: Boolean = false,
    @SerialName("is_hidden_gem") val isHiddenGem: Boolean = false,
    val fees: List<AttractionFee> = emptyList()
)

@Serializable
data class Accommodation(
    val id: Int,
    val name: String,
    @SerialName("accommodation_type") val accommodationType: String,
    @SerialName("indicative_price_paise") val indicativePricePaise: Long? = null,
    @SerialName("price_display") val priceDisplay: String = "",
    @SerialName("occupancy_basis") val occupancyBasis: String = "per_room_per_night",
    @SerialName("max_guests") val maxGuests: Int = 2,
    @SerialName("verification_status") val verificationStatus: String = "estimated",
    @SerialName("booking_url") val bookingUrl: String? = null,
    @SerialName("source_url") val sourceUrl: String? = null
) {
    val effectiveBookingUrl: String
        get() = bookingUrl ?: sourceUrl ?: "https://www.booking.com"
}

@Serializable
data class DestinationDetail(
    val id: Int,
    val name: String,
    val slug: String,
    val state: String,
    val region: String? = null,
    val description: String,
    val latitude: Double,
    val longitude: Double,
    @SerialName("destination_type") val destinationType: String,
    @SerialName("difficulty_level") val difficultyLevel: String = "easy",
    @SerialName("average_daily_budget_paise") val averageDailyBudgetPaise: Long = 200000L,
    @SerialName("best_months") val bestMonths: BestMonthsDto? = null,
    @SerialName("average_recommended_days") val averageRecommendedDays: Int = 3,
    val tags: List<String> = emptyList(),
    @SerialName("image_url") val imageUrl: String? = null,
    @SerialName("is_hidden_gem") val isHiddenGem: Boolean = false,
    @SerialName("source_url") val sourceUrl: String? = null,
    val attractions: List<Attraction> = emptyList(),
    val accommodations: List<Accommodation> = emptyList(),
    @SerialName("seasonal_conditions") val seasonalConditions: List<SeasonalConditionDto> = emptyList()
)
