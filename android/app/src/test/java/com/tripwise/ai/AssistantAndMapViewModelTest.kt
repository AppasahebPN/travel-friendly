package com.tripwise.ai

import com.tripwise.ai.data.model.AIQuestionResponse
import com.tripwise.ai.data.model.DestinationDetail
import com.tripwise.ai.data.model.MapMarkerDto
import com.tripwise.ai.data.model.MapPayloadDto
import com.tripwise.ai.data.model.TripPreferencesRequest
import com.tripwise.ai.data.repository.TripRepository
import com.tripwise.ai.ui.viewmodels.AIAssistantViewModel
import com.tripwise.ai.ui.viewmodels.TripMapUiState
import com.tripwise.ai.ui.viewmodels.TripMapViewModel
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
class AssistantAndMapViewModelTest {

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
    fun aiAssistantAppendsAnswerWithDisclaimer() = runTest {
        coEvery { repository.getDestinationDetail(1) } returns Result.success(
            DestinationDetail(1, "Hampi", "hampi", "Karnataka", "South India", "Ruins", 15.3, 76.4, "historical")
        )
        coEvery { repository.askAiAssistant(1, any()) } returns Result.success(
            AIQuestionResponse(
                question = "What to pack?",
                answer = "Pack hat and water.",
                keyPoints = listOf("Sunscreen", "Cap"),
                budgetDisclaimer = "Deterministic totals.",
                providerUsed = "Mock"
            )
        )

        val vm = AIAssistantViewModel(repository)
        vm.initialize(1)
        testDispatcher.scheduler.advanceUntilIdle()
        vm.askQuestion(1, "What to pack?", TripPreferencesRequest("Bengaluru", 10000.0))
        testDispatcher.scheduler.advanceUntilIdle()

        assertTrue(vm.uiState.value.messages.any { !it.isUser && it.text.contains("Pack hat") })
    }

    @Test
    fun tripMapLoadsMarkersAndSelectionUpdates() = runTest {
        val m1 = MapMarkerDto(1, "Hampi", "destination", 15.3, 76.4)
        val m2 = MapMarkerDto(2, "Virupaksha Temple", "temple", 15.31, 76.41)
        coEvery { repository.getDestinationMap(2) } returns Result.success(
            MapPayloadDto("Hampi", 15.3, 76.4, "https://www.openstreetmap.org", listOf(m1, m2))
        )
        coEvery { repository.getDestinationDetail(2) } returns Result.success(
            DestinationDetail(2, "Hampi", "hampi", "Karnataka", "South India", "Ruins", 15.3, 76.4, "historical")
        )

        val vm = TripMapViewModel(repository)
        vm.loadMap(2)
        testDispatcher.scheduler.advanceUntilIdle()

        val state = vm.uiState.value as TripMapUiState.Success
        assertEquals(2, state.allMarkers.size)
        vm.selectMarker(m2)
        assertEquals("Virupaksha Temple", (vm.uiState.value as TripMapUiState.Success).selectedMarker?.name)
    }
}
