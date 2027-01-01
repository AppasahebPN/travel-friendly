package com.tripwise.ai.ui.viewmodels

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.tripwise.ai.data.model.ConfigResponse
import com.tripwise.ai.data.model.DestinationBrief
import com.tripwise.ai.data.repository.TripRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

sealed interface HomeUiState {
    object Loading : HomeUiState
    data class Success(
        val popularDestinations: List<DestinationBrief>,
        val seasonalDestinations: List<DestinationBrief>,
        val hiddenGems: List<DestinationBrief>,
        val config: ConfigResponse? = null
    ) : HomeUiState
    data class Error(val message: String) : HomeUiState
}

class HomeViewModel(
    private val repository: TripRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow<HomeUiState>(HomeUiState.Loading)
    val uiState: StateFlow<HomeUiState> = _uiState.asStateFlow()

    private val _selectedOrigin = MutableStateFlow("New Delhi")
    val selectedOrigin: StateFlow<String> = _selectedOrigin.asStateFlow()

    init {
        loadHomeData()
    }

    fun selectOrigin(city: String) {
        _selectedOrigin.value = city
    }

    fun loadHomeData() {
        viewModelScope.launch {
            _uiState.value = HomeUiState.Loading
            val allDestResult = repository.getDestinations()
            val gemsResult = repository.getDestinations(isHiddenGem = true)
            val configResult = repository.getConfig()

            if (allDestResult.isSuccess) {
                val all = allDestResult.getOrDefault(emptyList())
                val gems = gemsResult.getOrDefault(emptyList())
                val config = configResult.getOrNull()

                // Split into popular (first few) and seasonal (nature/mountain)
                val popular = all.take(4)
                val seasonal = all.filter { it.destinationType in listOf("mountain", "hill_station", "nature") }.take(4)

                _uiState.value = HomeUiState.Success(
                    popularDestinations = popular,
                    seasonalDestinations = seasonal.ifEmpty { all.takeLast(3) },
                    hiddenGems = gems.ifEmpty { all.filter { it.isHiddenGem } },
                    config = config
                )
            } else {
                _uiState.value = HomeUiState.Error(
                    allDestResult.exceptionOrNull()?.localizedMessage
                        ?: "Unable to connect to travel service."
                )
            }
        }
    }
}
