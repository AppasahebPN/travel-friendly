package com.tripwise.ai.data.model

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class TransportOption(
    val id: Int,
    @SerialName("origin_name") val originName: String,
    @SerialName("destination_name") val destinationName: String,
    @SerialName("transport_type") val transportType: String,
    val provider: String? = null,
    @SerialName("estimated_price_paise") val estimatedPricePaise: Long? = null,
    @SerialName("price_display") val priceDisplay: String = "",
    @SerialName("price_basis") val priceBasis: String = "per_person",
    @SerialName("estimated_duration_minutes") val estimatedDurationMinutes: Int? = null,
    @SerialName("duration_display") val durationDisplay: String = "",
    @SerialName("source_url") val sourceUrl: String? = null,
    @SerialName("verification_status") val verificationStatus: String = "estimated"
)

@Serializable
data class WeatherOut(
    @SerialName("temperature_celsius") val temperatureCelsius: Double,
    @SerialName("condition_description") val conditionDescription: String,
    @SerialName("precipitation_probability_pct") val precipitationProbabilityPct: Int,
    @SerialName("is_live_forecast") val isLiveForecast: Boolean,
    val source: String,
    @SerialName("last_updated") val lastUpdated: String,
    @SerialName("safety_advisories") val safetyAdvisories: List<String> = emptyList()
)

@Serializable
data class ConfigResponse(
    @SerialName("app_name") val appName: String = "TripWise AI",
    val version: String = "1.0.0",
    @SerialName("demo_mode") val demoMode: Boolean = true,
    @SerialName("default_origin_cities") val defaultOriginCities: List<String> = emptyList(),
    @SerialName("supported_budget_bases") val supportedBudgetBases: List<String> = emptyList(),
    @SerialName("supported_paces") val supportedPaces: List<String> = emptyList(),
    val currency: String = "INR",
    @SerialName("currency_symbol") val currencySymbol: String = "₹",
    @SerialName("legal_disclaimer") val legalDisclaimer: String = ""
)

@Serializable
data class SavedTrip(
    val id: Int = 0,
    val title: String,
    @SerialName("origin_name") val originName: String,
    @SerialName("destination_id") val destinationId: Int,
    @SerialName("destination_name") val destinationName: String,
    @SerialName("duration_days") val durationDays: Int,
    @SerialName("traveler_count") val travelerCount: Int,
    @SerialName("budget_amount_paise") val budgetAmountPaise: Long,
    @SerialName("budget_basis") val budgetBasis: String,
    val pace: String = "moderate",
    val status: String = "saved",
    @SerialName("created_at") val createdAt: String = ""
)
