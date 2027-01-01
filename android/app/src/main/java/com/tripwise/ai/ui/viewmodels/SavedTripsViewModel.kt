package com.tripwise.ai.ui.viewmodels

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.tripwise.ai.data.local.SavedTripEntity
import com.tripwise.ai.data.repository.TripRepository
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch

class SavedTripsViewModel(
    private val repository: TripRepository
) : ViewModel() {

    val savedTrips: StateFlow<List<SavedTripEntity>> = repository.getAllSavedTrips()
        .stateIn(
            scope = viewModelScope,
            started = SharingStarted.WhileSubscribed(5000),
            initialValue = emptyList()
        )

    fun deleteTrip(tripId: Long) {
        viewModelScope.launch {
            repository.deleteTripLocally(tripId)
        }
    }
}
