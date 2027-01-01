package com.tripwise.ai.ui.viewmodels

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.tripwise.ai.data.model.DestinationRecommendation
import com.tripwise.ai.data.model.TripPreferencesRequest
import com.tripwise.ai.data.repository.TripRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

sealed interface RecommendationsUiState {
    object Idle : RecommendationsUiState
    object Loading : RecommendationsUiState
    data class Success(
        val recommendations: List<DestinationRecommendation>,
        val filteredRecommendations: List<DestinationRecommendation>,
        val sortBy: String = "match", // "match", "price_low", "price_high"
        val filterType: String? = null
    ) : RecommendationsUiState
    data class Error(val message: String) : RecommendationsUiState
}

class RecommendationsViewModel(
    private val repository: TripRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow<RecommendationsUiState>(RecommendationsUiState.Idle)
    val uiState: StateFlow<RecommendationsUiState> = _uiState.asStateFlow()

    private var currentPreferences: TripPreferencesRequest? = null

    fun loadRecommendations(preferences: TripPreferencesRequest) {
        currentPreferences = preferences
        viewModelScope.launch {
            _uiState.value = RecommendationsUiState.Loading
            val result = repository.previewTrip(preferences)
            if (result.isSuccess) {
                val list = result.getOrNull()?.recommendations ?: emptyList()
                _uiState.value = RecommendationsUiState.Success(
                    recommendations = list,
                    filteredRecommendations = list
                )
            } else {
                _uiState.value = RecommendationsUiState.Error(
                    result.exceptionOrNull()?.localizedMessage
                        ?: "Failed to load destination recommendations."
                )
            }
        }
    }

    fun setSortBy(sortBy: String) {
        val current = _uiState.value as? RecommendationsUiState.Success ?: return
        val sorted = when (sortBy) {
            "price_low" -> current.filteredRecommendations.sortedBy { it.estimatedCostPerPersonPaise }
            "price_high" -> current.filteredRecommendations.sortedByDescending { it.estimatedCostPerPersonPaise }
            else -> current.filteredRecommendations.sortedByDescending { it.score?.totalScore ?: 0.0 }
        }
        _uiState.value = current.copy(
            sortBy = sortBy,
            filteredRecommendations = sorted
        )
    }

    fun filterByType(type: String?) {
        val current = _uiState.value as? RecommendationsUiState.Success ?: return
        val filtered = if (type == null) {
            current.recommendations
        } else {
            current.recommendations.filter { it.destination.destinationType.equals(type, ignoreCase = true) }
        }
        _uiState.value = current.copy(
            filterType = type,
            filteredRecommendations = filtered
        )
    }
}
