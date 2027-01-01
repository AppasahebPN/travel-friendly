package com.tripwise.ai.ui.viewmodels

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.tripwise.ai.data.local.SavedTripEntity
import com.tripwise.ai.data.model.GenerateItineraryRequest
import com.tripwise.ai.data.model.GeneratedItineraryOut
import com.tripwise.ai.data.repository.TripRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import kotlinx.serialization.encodeToString
import kotlinx.serialization.json.Json

sealed interface ItineraryUiState {
    object Loading : ItineraryUiState
    data class Success(
        val itinerary: GeneratedItineraryOut,
        val isSaved: Boolean = false,
        val saveSuccessMessage: String? = null
    ) : ItineraryUiState
    data class Error(val message: String) : ItineraryUiState
}

class ItineraryViewModel(
    private val repository: TripRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow<ItineraryUiState>(ItineraryUiState.Loading)
    val uiState: StateFlow<ItineraryUiState> = _uiState.asStateFlow()

    private var currentRequest: GenerateItineraryRequest? = null

    fun loadItinerary(
        destinationId: Int,
        originCity: String = "New Delhi",
        durationDays: Int = 3,
        travelerCount: Int = 2,
        budgetAmount: Double = 15000.0,
        pace: String = "moderate"
    ) {
        val req = GenerateItineraryRequest(
            destinationId = destinationId,
            originCity = originCity,
            durationDays = durationDays,
            travelerCount = travelerCount,
            budgetAmount = budgetAmount,
            pace = pace
        )
        currentRequest = req

        viewModelScope.launch {
            _uiState.value = ItineraryUiState.Loading
            val result = repository.generateItinerary(req)
            if (result.isSuccess) {
                _uiState.value = ItineraryUiState.Success(
                    itinerary = result.getOrThrow()
                )
            } else {
                _uiState.value = ItineraryUiState.Error(
                    result.exceptionOrNull()?.localizedMessage ?: "Failed to generate itinerary."
                )
            }
        }
    }

    fun removeActivityFromDay(dayNumber: Int, activityId: Int) {
        val current = _uiState.value as? ItineraryUiState.Success ?: return
        val currentItin = current.itinerary

        val updatedDays = currentItin.days.map { day ->
            if (day.dayNumber == dayNumber) {
                val updatedActivities = day.activities.filter { it.id != activityId }
                val entryTotal = updatedActivities.sumOf { it.entryFeePaise }
                val transitTotal = updatedActivities.sumOf { it.localTransportCostPaise }
                val mealTotal = day.mealBreaks.sumOf { it.estimatedCostPaise }
                day.copy(
                    activities = updatedActivities,
                    dailySpendPaise = entryTotal + transitTotal + mealTotal,
                    dailySpendDisplay = "₹${(entryTotal + transitTotal + mealTotal) / 100}"
                )
            } else {
                day
            }
        }

        val newTotalSpend = updatedDays.sumOf { it.dailySpendPaise }
        val newEntryTotal = updatedDays.sumOf { it.activities.sumOf { a -> a.entryFeePaise } }
        val updatedItin = currentItin.copy(
            days = updatedDays,
            totalSpendPaise = newTotalSpend,
            totalSpendDisplay = "₹${newTotalSpend / 100}",
            totalEntryFeesPaise = newEntryTotal,
            totalEntryFeesDisplay = "₹${newEntryTotal / 100}"
        )

        _uiState.value = current.copy(itinerary = updatedItin)
    }

    fun saveTrip() {
        val current = _uiState.value as? ItineraryUiState.Success ?: return
        val itin = current.itinerary
        val req = currentRequest

        viewModelScope.launch {
            val json = Json { ignoreUnknownKeys = true }
            val itinJson = json.encodeToString(itin)

            val entity = SavedTripEntity(
                title = "${itin.destinationName} Adventure",
                originName = req?.originCity ?: "New Delhi",
                destinationId = itin.destinationId,
                destinationName = itin.destinationName,
                durationDays = itin.durationDays,
                travelerCount = itin.travelerCount,
                budgetAmountPaise = (req?.budgetAmount ?: 15000.0).toLong() * 100,
                budgetBasis = req?.budgetBasis ?: "per_person",
                pace = itin.pace,
                status = "saved",
                itineraryJson = itinJson
            )

            repository.saveTripLocally(entity)
            _uiState.value = current.copy(
                isSaved = true,
                saveSuccessMessage = "Trip saved for offline access!"
            )
        }
    }
}
