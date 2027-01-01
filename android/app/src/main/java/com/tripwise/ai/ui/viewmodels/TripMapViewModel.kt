package com.tripwise.ai.ui.viewmodels

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.tripwise.ai.data.model.Accommodation
import com.tripwise.ai.data.model.MapMarkerDto
import com.tripwise.ai.data.model.MapPayloadDto
import com.tripwise.ai.data.repository.TripRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

sealed interface TripMapUiState {
    object Loading : TripMapUiState
    data class Success(
        val mapPayload: MapPayloadDto,
        val accommodations: List<Accommodation> = emptyList(),
        val allMarkers: List<MapMarkerDto>,
        val selectedMarker: MapMarkerDto? = null,
        val itineraryRouteNames: List<String> = emptyList()
    ) : TripMapUiState
    data class Error(val message: String) : TripMapUiState
}

class TripMapViewModel(
    private val repository: TripRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow<TripMapUiState>(TripMapUiState.Loading)
    val uiState: StateFlow<TripMapUiState> = _uiState.asStateFlow()

    fun loadMap(destinationId: Int) {
        viewModelScope.launch {
            _uiState.value = TripMapUiState.Loading
            val mapResult = repository.getDestinationMap(destinationId)
            val detailResult = repository.getDestinationDetail(destinationId)

            if (mapResult.isSuccess) {
                val payload = mapResult.getOrThrow()
                val detail = detailResult.getOrNull()
                val stays = detail?.accommodations ?: emptyList()

                // Append accommodation marker stubs offset deterministically near center if missing lat/lon
                val stayMarkers = stays.mapIndexed { idx, stay ->
                    MapMarkerDto(
                        id = 10000 + stay.id,
                        name = stay.name,
                        type = "accommodation",
                        latitude = payload.centerLatitude + ((idx + 1) * 0.008),
                        longitude = payload.centerLongitude - ((idx + 1) * 0.006),
                        osmUrl = payload.osmUrl,
                        directionsUrl = payload.osmUrl,
                        distanceFromCenterKm = 0.9 * (idx + 1)
                    )
                }

                val combined = payload.markers + stayMarkers
                val routeNames = payload.markers.filter { it.type != "destination" }.map { it.name }

                _uiState.value = TripMapUiState.Success(
                    mapPayload = payload,
                    accommodations = stays,
                    allMarkers = combined,
                    selectedMarker = combined.firstOrNull(),
                    itineraryRouteNames = routeNames
                )
            } else {
                _uiState.value = TripMapUiState.Error(
                    mapResult.exceptionOrNull()?.localizedMessage ?: "Failed to load map data."
                )
            }
        }
    }

    fun selectMarker(marker: MapMarkerDto) {
        val current = _uiState.value as? TripMapUiState.Success ?: return
        _uiState.value = current.copy(selectedMarker = marker)
    }
}
