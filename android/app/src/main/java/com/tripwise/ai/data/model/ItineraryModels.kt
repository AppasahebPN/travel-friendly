package com.tripwise.ai.data.model

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class GenerateItineraryRequest(
    @SerialName("destination_id") val destinationId: Int,
    @SerialName("origin_city") val originCity: String = "New Delhi",
    @SerialName("duration_days") val durationDays: Int = 3,
    @SerialName("traveler_count") val travelerCount: Int = 1,
    @SerialName("budget_amount") val budgetAmount: Double = 15000.0,
    @SerialName("budget_basis") val budgetBasis: String = "per_person",
    val pace: String = "moderate",
    val interests: List<String> = emptyList()
)

@Serializable
data class ActivityOut(
    val id: Int,
    val name: String,
    val description: String,
    val category: String,
    val latitude: Double? = null,
    val longitude: Double? = null,
    @SerialName("time_slot") val timeSlot: String,
    @SerialName("start_time") val startTime: String,
    @SerialName("end_time") val endTime: String,
    @SerialName("visit_duration_minutes") val visitDurationMinutes: Int,
    @SerialName("travel_time_to_next_minutes") val travelTimeToNextMinutes: Int = 0,
    @SerialName("distance_to_next_km") val distanceToNextKm: Double = 0.0,
    @SerialName("entry_fee_paise") val entryFeePaise: Long = 0,
    @SerialName("entry_fee_display") val entryFeeDisplay: String = "",
    @SerialName("local_transport_cost_paise") val localTransportCostPaise: Long = 0,
    @SerialName("local_transport_display") val localTransportDisplay: String = "",
    @SerialName("permit_required") val permitRequired: Boolean = false,
    @SerialName("is_hidden_gem") val isHiddenGem: Boolean = false,
    @SerialName("booking_url") val bookingUrl: String? = null,
    val notes: String? = null
)

@Serializable
data class MealBreakOut(
    @SerialName("meal_type") val mealType: String,
    @SerialName("time_slot") val timeSlot: String,
    val suggestion: String,
    @SerialName("estimated_cost_paise") val estimatedCostPaise: Long,
    @SerialName("estimated_cost_display") val estimatedCostDisplay: String = ""
)

@Serializable
data class ItineraryDayPlanOut(
    @SerialName("day_number") val dayNumber: Int,
    @SerialName("date_str") val dateStr: String? = null,
    val title: String,
    val theme: String,
    val activities: List<ActivityOut> = emptyList(),
    @SerialName("meal_breaks") val mealBreaks: List<MealBreakOut> = emptyList(),
    @SerialName("daily_spend_paise") val dailySpendPaise: Long = 0,
    @SerialName("daily_spend_display") val dailySpendDisplay: String = "",
    @SerialName("daily_travel_time_minutes") val dailyTravelTimeMinutes: Int = 0,
    @SerialName("daily_distance_km") val dailyDistanceKm: Double = 0.0,
    val warnings: List<String> = emptyList(),
    @SerialName("is_provisional") val isProvisional: Boolean = false
)

@Serializable
data class GeneratedItineraryOut(
    @SerialName("destination_id") val destinationId: Int,
    @SerialName("destination_name") val destinationName: String,
    @SerialName("duration_days") val durationDays: Int,
    @SerialName("traveler_count") val travelerCount: Int,
    val pace: String,
    val days: List<ItineraryDayPlanOut> = emptyList(),
    @SerialName("total_spend_paise") val totalSpendPaise: Long,
    @SerialName("total_spend_display") val totalSpendDisplay: String = "",
    @SerialName("total_entry_fees_paise") val totalEntryFeesPaise: Long,
    @SerialName("total_entry_fees_display") val totalEntryFeesDisplay: String = "",
    @SerialName("total_local_transport_paise") val totalLocalTransportPaise: Long,
    @SerialName("total_local_transport_display") val totalLocalTransportDisplay: String = "",
    val warnings: List<String> = emptyList()
)
