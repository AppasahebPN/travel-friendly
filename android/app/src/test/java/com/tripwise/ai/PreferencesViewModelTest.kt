package com.tripwise.ai

import com.tripwise.ai.ui.viewmodels.PreferencesViewModel
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test

class PreferencesViewModelTest {

    private lateinit var viewModel: PreferencesViewModel

    @Before
    fun setUp() {
        viewModel = PreferencesViewModel()
    }

    @Test
    fun defaultFormState_hasValidDefaults() {
        val state = viewModel.formState.value
        assertEquals("New Delhi", state.originCity)
        assertEquals("15000", state.budgetAmountStr)
        assertEquals("per_person", state.budgetBasis)
        assertEquals(2, state.travelerCount)
        assertEquals(3, state.durationDays)
    }

    @Test
    fun updateBudgetBasis_changesToTotalGroup() {
        viewModel.updateBudgetBasis("total_group")
        val state = viewModel.formState.value
        assertEquals("total_group", state.budgetBasis)

        // Ensure build request preserves total_group
        val req = viewModel.validateAndBuildRequest()
        assertNotNull(req)
        assertEquals("total_group", req!!.budgetBasis)
    }

    @Test
    fun invalidBudget_returnsNullAndSetsErrorMessage() {
        viewModel.updateBudget("not_a_number")
        val req = viewModel.validateAndBuildRequest()
        assertNull(req)
        assertNotNull(viewModel.formState.value.errorMessage)
    }

    @Test
    fun travelerCount_enforcesMinAndMaxBounds() {
        viewModel.updateTravelerCount(0) // Below min 1
        assertEquals(2, viewModel.formState.value.travelerCount)

        viewModel.updateTravelerCount(5)
        assertEquals(5, viewModel.formState.value.travelerCount)

        viewModel.updateTravelerCount(25) // Above max 20
        assertEquals(5, viewModel.formState.value.travelerCount)
    }

    @Test
    fun durationDays_enforcesBounds() {
        viewModel.updateDuration(0) // Below 1
        assertEquals(3, viewModel.formState.value.durationDays)

        viewModel.updateDuration(7)
        assertEquals(7, viewModel.formState.value.durationDays)

        viewModel.updateDuration(20) // Above 14
        assertEquals(7, viewModel.formState.value.durationDays)
    }

    @Test
    fun toggleInterest_addsAndRemovesTags() {
        viewModel.toggleInterest("heritage")
        assertTrue(viewModel.formState.value.selectedInterests.contains("heritage"))

        viewModel.toggleInterest("heritage")
        assertFalse(viewModel.formState.value.selectedInterests.contains("heritage"))
    }
}
