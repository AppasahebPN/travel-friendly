package com.tripwise.ai

import com.tripwise.ai.data.model.*
import com.tripwise.ai.data.repository.TripRepository
import com.tripwise.ai.ui.viewmodels.RecommendationsUiState
import com.tripwise.ai.ui.viewmodels.RecommendationsViewModel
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
class RecommendationsViewModelTest {

    private val repository: TripRepository = mockk()
    private lateinit var viewModel: RecommendationsViewModel
    private val testDispatcher = StandardTestDispatcher()

    @Before
    fun setUp() {
        Dispatchers.setMain(testDispatcher)
        viewModel = RecommendationsViewModel(repository)
    }

    @After
    fun tearDown() {
        Dispatchers.resetMain()
    }

    @Test
    fun loadRecommendations_successUpdatesState() = runTest {
        val dest1 = DestinationBrief(
            id = 1,
            name = "Meghalaya",
            slug = "meghalaya",
            state = "Meghalaya",
            description = "Living root bridges",
            latitude = 25.4,
            longitude = 91.3,
            destinationType = "nature"
        )
        val rec1 = DestinationRecommendation(
            destination = dest1,
            estimatedCostPerPersonPaise = 850000,
            matchReason = "Great nature trails"
        )

        coEvery { repository.previewTrip(any()) } returns Result.success(
            TripPreviewResponse(recommendations = listOf(rec1))
        )

        val prefs = TripPreferencesRequest(
            originCity = "New Delhi",
            budgetAmount = 15000.0,
            travelerCount = 2,
            durationDays = 4
        )

        viewModel.loadRecommendations(prefs)
        testDispatcher.scheduler.advanceUntilIdle()

        val state = viewModel.uiState.value
        assertTrue(state is RecommendationsUiState.Success)
        val success = state as RecommendationsUiState.Success
        assertEquals(1, success.recommendations.size)
        assertEquals("Meghalaya", success.recommendations[0].destination.name)
    }
}
