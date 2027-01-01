package com.tripwise.ai.ui.viewmodels

import androidx.lifecycle.ViewModel
import com.tripwise.ai.data.model.TripPreferencesRequest
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow

data class PreferencesFormState(
    val originCity: String = "New Delhi",
    val budgetAmountStr: String = "15000",
    val budgetBasis: String = "per_person", // "per_person" or "total_group"
    val travelerCount: Int = 2,
    val durationDays: Int = 3,
    val pace: String = "moderate", // "relaxed", "moderate", "fast"
    val accommodationPreference: String = "budget",
    val crowdPreference: String = "moderate",
    val selectedInterests: Set<String> = setOf("nature", "trekking"),
    val errorMessage: String? = null
)

class PreferencesViewModel : ViewModel() {

    private val _formState = MutableStateFlow(PreferencesFormState())
    val formState: StateFlow<PreferencesFormState> = _formState.asStateFlow()

    fun updateOrigin(city: String) {
        _formState.value = _formState.value.copy(originCity = city)
    }

    fun updateBudget(amount: String) {
        _formState.value = _formState.value.copy(budgetAmountStr = amount)
    }

    fun updateBudgetBasis(basis: String) {
        _formState.value = _formState.value.copy(budgetBasis = basis)
    }

    fun updateTravelerCount(count: Int) {
        if (count in 1..20) {
            _formState.value = _formState.value.copy(travelerCount = count)
        }
    }

    fun updateDuration(days: Int) {
        if (days in 1..14) {
            _formState.value = _formState.value.copy(durationDays = days)
        }
    }

    fun updatePace(pace: String) {
        _formState.value = _formState.value.copy(pace = pace)
    }

    fun updateAccommodation(pref: String) {
        _formState.value = _formState.value.copy(accommodationPreference = pref)
    }

    fun updateCrowd(pref: String) {
        _formState.value = _formState.value.copy(crowdPreference = pref)
    }

    fun toggleInterest(interest: String) {
        val current = _formState.value.selectedInterests.toMutableSet()
        if (current.contains(interest)) {
            current.remove(interest)
        } else {
            current.add(interest)
        }
        _formState.value = _formState.value.copy(selectedInterests = current)
    }

    fun validateAndBuildRequest(): TripPreferencesRequest? {
        val state = _formState.value
        val budget = state.budgetAmountStr.toDoubleOrNull()
        if (budget == null || budget <= 0) {
            _formState.value = state.copy(errorMessage = "Please enter a valid budget amount")
            return null
        }
        if (state.originCity.isBlank()) {
            _formState.value = state.copy(errorMessage = "Please select your starting city")
            return null
        }

        _formState.value = state.copy(errorMessage = null)
        return TripPreferencesRequest(
            originCity = state.originCity.trim(),
            budgetAmount = budget,
            budgetBasis = state.budgetBasis,
            travelerCount = state.travelerCount,
            durationDays = state.durationDays,
            interests = state.selectedInterests.toList(),
            accommodationPreference = state.accommodationPreference,
            crowdPreference = state.crowdPreference,
            travelPace = state.pace
        )
    }
}
