package com.tripwise.ai

import com.tripwise.ai.data.model.DestinationBrief
import com.tripwise.ai.data.model.DestinationSearchResponse
import com.tripwise.ai.data.repository.TripRepository
import com.tripwise.ai.ui.viewmodels.ExploreUiState
import com.tripwise.ai.ui.viewmodels.ExploreViewModel
import io.mockk.coEvery
import io.mockk.mockk
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.test.*
import org.junit.After
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test

@OptIn(ExperimentalCoroutinesApi::class)
class ExploreViewModelTest {

    private val repository: TripRepository = mockk()
    private val testDispatcher = StandardTestDispatcher()

    @Before
    fun setUp() {
        Dispatchers.setMain(testDispatcher)
    }

    @After
    fun tearDown() {
        Dispatchers.resetMain()
    }

    @Test
    fun exploreLoadsFiltersAndCapsCompareSelectionAtThree() = runTest {
        val sample = listOf(
            DestinationBrief(1, "Meghalaya", "meghalaya", "Meghalaya", "Northeast India", "Clouds", 25.4, 91.3, "nature"),
            DestinationBrief(2, "Hampi", "hampi", "Karnataka", "South India", "Ruins", 15.3, 76.4, "historical"),
            DestinationBrief(3, "Gokarna", "gokarna", "Karnataka", "South India", "Beaches", 14.5, 74.3, "beach"),
            DestinationBrief(4, "Coorg", "coorg", "Karnataka", "South India", "Coffee", 12.4, 75.7, "hill_station")
        )
        coEvery {
            repository.searchDestinations(any(), any(), any(), any(), any(), any(), any(), any(), any(), any())
        } returns Result.success(DestinationSearchResponse(items = sample, total = sample.size))

        val vm = ExploreViewModel(repository)
        testDispatcher.scheduler.advanceUntilIdle()

        val state = vm.uiState.value as ExploreUiState.Success
        assertEquals(4, state.destinations.size)

        vm.toggleCompareSelection(1)
        vm.toggleCompareSelection(2)
        vm.toggleCompareSelection(3)
        vm.toggleCompareSelection(4) // Should be capped at 3
        assertEquals(listOf(1, 2, 3), vm.filters.value.compareIds)

        vm.toggleMapView(true)
        assertTrue(vm.filters.value.isMapView)
    }
}
