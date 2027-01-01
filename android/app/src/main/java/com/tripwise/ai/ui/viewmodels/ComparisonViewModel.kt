package com.tripwise.ai.ui.viewmodels

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.tripwise.ai.data.model.DestinationDetail
import com.tripwise.ai.data.model.TransportOption
import com.tripwise.ai.data.model.WeatherOut
import com.tripwise.ai.data.repository.TripRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

data class ComparedDestinationEntry(
    val detail: DestinationDetail,
    val weather: WeatherOut? = null,
    val cheapestTransport: TransportOption? = null
)

sealed interface ComparisonUiState {
    object Idle : ComparisonUiState
    object Loading : ComparisonUiState
    data class Success(val entries: List<ComparedDestinationEntry>) : ComparisonUiState
    data class Error(val message: String) : ComparisonUiState
}

class ComparisonViewModel(
    private val repository: TripRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow<ComparisonUiState>(ComparisonUiState.Idle)
    val uiState: StateFlow<ComparisonUiState> = _uiState.asStateFlow()

    fun loadComparison(ids: List<Int>, originCity: String = "New Delhi") {
        val uniqueIds = ids.distinct().take(3)
        if (uniqueIds.size < 2) {
            _uiState.value = ComparisonUiState.Error("Select 2 or 3 destinations to compare.")
            return
        }
        viewModelScope.launch {
            _uiState.value = ComparisonUiState.Loading
            val result = repository.compareDestinations(uniqueIds)
            if (result.isSuccess) {
                val destinations = result.getOrThrow().destinations
                val entries = destinations.map { detail ->
                    val weather = repository.getDestinationWeather(detail.id).getOrNull()
                    val transport = repository.getTransportOptions(detail.id, originCity)
                        .getOrNull()
                        ?.minByOrNull { it.estimatedPricePaise ?: Long.MAX_VALUE }
                    ComparedDestinationEntry(
                        detail = detail,
                        weather = weather,
                        cheapestTransport = transport
                    )
                }
                _uiState.value = ComparisonUiState.Success(entries)
            } else {
                _uiState.value = ComparisonUiState.Error(
                    result.exceptionOrNull()?.localizedMessage ?: "Unable to compare destinations."
                )
            }
        }
    }
}
