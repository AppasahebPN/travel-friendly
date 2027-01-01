package com.tripwise.ai

import com.tripwise.ai.data.local.LocalExpenseEntity
import com.tripwise.ai.data.model.BudgetBreakdown
import com.tripwise.ai.data.model.TripPreferencesRequest
import com.tripwise.ai.data.repository.TripRepository
import com.tripwise.ai.ui.viewmodels.ExpenseTrackerViewModel
import io.mockk.coEvery
import io.mockk.every
import io.mockk.mockk
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.flow.flowOf
import kotlinx.coroutines.test.*
import org.junit.After
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test

@OptIn(ExperimentalCoroutinesApi::class)
class ExpenseTrackerViewModelTest {

    private val repository: TripRepository = mockk(relaxed = true)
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
    fun calculatesVarianceAndBalancesAndValidatesInput() = runTest {
        val expenses = listOf(
            LocalExpenseEntity(1, 1L, "food", "Lunch", 200000L, paidBy = "Aarav", splitAmongCount = 2, isShared = true),
            LocalExpenseEntity(2, 1L, "transport", "Auto", 100000L, paidBy = "Diya", splitAmongCount = 2, isShared = true)
        )
        coEvery { repository.getLatestTripForDestination(any()) } returns null
        coEvery { repository.getBudgetBreakdown(any(), any()) } returns Result.success(
            BudgetBreakdown(
                totalCostPaise = 500000L,
                perPersonCostPaise = 250000L,
                budgetLimitPaise = 400000L,
                remainingPaise = 150000L
            )
        )
        every { repository.getLocalExpenses(any()) } returns flowOf(expenses)

        val vm = ExpenseTrackerViewModel(repository)
        vm.bindTrip(1L, 1, TripPreferencesRequest(originCity = "New Delhi", budgetAmount = 5000.0, travelerCount = 2))
        testDispatcher.scheduler.advanceUntilIdle()

        assertEquals(300000L, vm.uiState.value.actualTotalPaise)
        assertEquals(200000L, vm.uiState.value.variancePaise)
        assertEquals(100000L, vm.uiState.value.balancesPaise["Aarav"])
        assertFalse(vm.addExpense("", "food", "-5", "Self", true, 2))
    }
}
