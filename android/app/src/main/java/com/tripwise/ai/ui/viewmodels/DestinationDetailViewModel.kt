package com.tripwise.ai.ui.viewmodels

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.tripwise.ai.data.model.DestinationDetail
import com.tripwise.ai.data.model.WeatherOut
import com.tripwise.ai.data.repository.TripRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

sealed interface DestinationDetailUiState {
    object Loading : DestinationDetailUiState
    data class Success(
        val destination: DestinationDetail,
        val weather: WeatherOut? = null
    ) : DestinationDetailUiState
    data class Error(val message: String) : DestinationDetailUiState
}

class DestinationDetailViewModel(
    private val repository: TripRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow<DestinationDetailUiState>(DestinationDetailUiState.Loading)
    val uiState: StateFlow<DestinationDetailUiState> = _uiState.asStateFlow()

    fun loadDestination(destinationId: Int) {
        viewModelScope.launch {
            _uiState.value = DestinationDetailUiState.Loading
            val destResult = repository.getDestinationDetail(destinationId)
            val weatherResult = repository.getDestinationWeather(destinationId)

            if (destResult.isSuccess) {
                _uiState.value = DestinationDetailUiState.Success(
                    destination = destResult.getOrThrow(),
                    weather = weatherResult.getOrNull()
                )
            } else {
                _uiState.value = DestinationDetailUiState.Error(
                    destResult.exceptionOrNull()?.localizedMessage ?: "Failed to load destination details."
                )
            }
        }
    }
}
