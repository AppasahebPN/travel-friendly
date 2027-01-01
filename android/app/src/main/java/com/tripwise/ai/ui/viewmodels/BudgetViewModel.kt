package com.tripwise.ai.ui.viewmodels

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.tripwise.ai.data.model.BudgetBreakdown
import com.tripwise.ai.data.model.TripPreferencesRequest
import com.tripwise.ai.data.repository.TripRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

sealed interface BudgetUiState {
    object Loading : BudgetUiState
    data class Success(
        val budget: BudgetBreakdown,
        val isCostSavingModeEnabled: Boolean = false,
        val costSavingSuggestions: List<String> = emptyList()
    ) : BudgetUiState
    data class Error(val message: String) : BudgetUiState
}

class BudgetViewModel(
    private val repository: TripRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow<BudgetUiState>(BudgetUiState.Loading)
    val uiState: StateFlow<BudgetUiState> = _uiState.asStateFlow()

    fun loadBudget(destinationId: Int, preferences: TripPreferencesRequest) {
        viewModelScope.launch {
            _uiState.value = BudgetUiState.Loading
            val result = repository.getBudgetBreakdown(destinationId, preferences)
            if (result.isSuccess) {
                val budget = result.getOrThrow()
                val suggestions = buildCostSavingSuggestions(budget)
                _uiState.value = BudgetUiState.Success(
                    budget = budget,
                    costSavingSuggestions = suggestions
                )
            } else {
                _uiState.value = BudgetUiState.Error(
                    result.exceptionOrNull()?.localizedMessage ?: "Failed to calculate budget."
                )
            }
        }
    }

    fun toggleCostSavingMode() {
        val current = _uiState.value as? BudgetUiState.Success ?: return
        _uiState.value = current.copy(
            isCostSavingModeEnabled = !current.isCostSavingModeEnabled
        )
    }

    private fun buildCostSavingSuggestions(budget: BudgetBreakdown): List<String> {
        val list = mutableListOf<String>()
        list.add("Opt for overnight sleeper trains or state buses to eliminate 1 night's stay expense.")
        list.add("Choose verified hostels or family homestays with kitchen access.")
        if (budget.travelerCount > 1) {
            list.add("Rent a self-drive scooter (split between 2 travelers: ~₹300/person/day) instead of autos.")
        }
        list.add("Dine at authentic local dhabas for delicious, hygienic regional meals under ₹150.")
        return list
    }
}
