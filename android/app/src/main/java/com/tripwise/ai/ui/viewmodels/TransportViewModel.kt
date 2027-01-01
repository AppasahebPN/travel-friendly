package com.tripwise.ai.ui.viewmodels

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.tripwise.ai.data.model.TransportOption
import com.tripwise.ai.data.repository.TripRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

sealed interface TransportUiState {
    object Loading : TransportUiState
    data class Success(
        val options: List<TransportOption>,
        val estimatedFuelPerLiter: Double = 104.5,
        val scooterMileageKmPerLiter: Double = 42.0
    ) : TransportUiState
    data class Error(val message: String) : TransportUiState
}

class TransportViewModel(
    private val repository: TripRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow<TransportUiState>(TransportUiState.Loading)
    val uiState: StateFlow<TransportUiState> = _uiState.asStateFlow()

    fun loadTransportOptions(destinationId: Int, originCity: String) {
        viewModelScope.launch {
            _uiState.value = TransportUiState.Loading
            val result = repository.getTransportOptions(destinationId, originCity)
            if (result.isSuccess) {
                _uiState.value = TransportUiState.Success(
                    options = result.getOrThrow()
                )
            } else {
                _uiState.value = TransportUiState.Error(
                    result.exceptionOrNull()?.localizedMessage ?: "Failed to load transport options."
                )
            }
        }
    }

    fun onBookingClicked(provider: String, url: String) {
        viewModelScope.launch {
            repository.recordBookingClick(provider, url)
        }
    }
}
