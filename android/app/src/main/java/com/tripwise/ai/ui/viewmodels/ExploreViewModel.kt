package com.tripwise.ai.ui.viewmodels

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.tripwise.ai.data.model.DestinationBrief
import com.tripwise.ai.data.repository.TripRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

data class ExploreFilterState(
    val query: String = "",
    val selectedRegion: String? = null,
    val selectedState: String? = null,
    val selectedInterest: String? = null,
    val maxDailyBudgetInr: Long? = null,
    val maxDurationDays: Int? = null,
    val selectedMonth: Int? = null,
    val hiddenGemsOnly: Boolean = false,
    val sortBy: String = "name",
    val isMapView: Boolean = false,
    val compareIds: List<Int> = emptyList()
)

sealed interface ExploreUiState {
    object Loading : ExploreUiState
    data class Success(
        val destinations: List<DestinationBrief>,
        val totalCount: Int
    ) : ExploreUiState
    data class Error(val message: String) : ExploreUiState
}

class ExploreViewModel(
    private val repository: TripRepository
) : ViewModel() {

    private val _filters = MutableStateFlow(ExploreFilterState())
    val filters: StateFlow<ExploreFilterState> = _filters.asStateFlow()

    private val _uiState = MutableStateFlow<ExploreUiState>(ExploreUiState.Loading)
    val uiState: StateFlow<ExploreUiState> = _uiState.asStateFlow()

    init {
        loadDestinations()
    }

    fun updateQuery(query: String) {
        _filters.value = _filters.value.copy(query = query)
        loadDestinations()
    }

    fun selectRegion(region: String?) {
        _filters.value = _filters.value.copy(selectedRegion = region)
        loadDestinations()
    }

    fun selectState(state: String?) {
        _filters.value = _filters.value.copy(selectedState = state)
        loadDestinations()
    }

    fun selectInterest(interest: String?) {
        _filters.value = _filters.value.copy(selectedInterest = interest)
        loadDestinations()
    }

    fun selectMaxBudgetInr(budgetInr: Long?) {
        _filters.value = _filters.value.copy(maxDailyBudgetInr = budgetInr)
        loadDestinations()
    }

    fun selectMaxDuration(days: Int?) {
        _filters.value = _filters.value.copy(maxDurationDays = days)
        loadDestinations()
    }

    fun selectSeasonMonth(month: Int?) {
        _filters.value = _filters.value.copy(selectedMonth = month)
        loadDestinations()
    }

    fun toggleHiddenGemsOnly() {
        _filters.value = _filters.value.copy(hiddenGemsOnly = !_filters.value.hiddenGemsOnly)
        loadDestinations()
    }

    fun setSortBy(sortBy: String) {
        _filters.value = _filters.value.copy(sortBy = sortBy)
        loadDestinations()
    }

    fun toggleMapView(showMap: Boolean) {
        _filters.value = _filters.value.copy(isMapView = showMap)
    }

    fun toggleCompareSelection(destinationId: Int) {
        val current = _filters.value.compareIds.toMutableList()
        if (current.contains(destinationId)) {
            current.remove(destinationId)
        } else if (current.size < 3) {
            current.add(destinationId)
        }
        _filters.value = _filters.value.copy(compareIds = current)
    }

    fun clearFilters() {
        _filters.value = ExploreFilterState(
            isMapView = _filters.value.isMapView,
            compareIds = _filters.value.compareIds
        )
        loadDestinations()
    }

    fun loadDestinations() {
        val f = _filters.value
        viewModelScope.launch {
            _uiState.value = ExploreUiState.Loading
            val result = repository.searchDestinations(
                search = f.query.trim().ifBlank { null },
                region = f.selectedRegion,
                state = f.selectedState?.trim()?.ifBlank { null },
                interest = f.selectedInterest,
                isHiddenGem = if (f.hiddenGemsOnly) true else null,
                maxBudgetPerDayPaise = f.maxDailyBudgetInr?.times(100L),
                maxDurationDays = f.maxDurationDays,
                seasonMonth = f.selectedMonth,
                sortBy = f.sortBy
            )
            if (result.isSuccess) {
                val resp = result.getOrThrow()
                _uiState.value = ExploreUiState.Success(
                    destinations = resp.items,
                    totalCount = resp.total
                )
            } else {
                _uiState.value = ExploreUiState.Error(
                    result.exceptionOrNull()?.localizedMessage ?: "Failed to load destinations."
                )
            }
        }
    }
}
