package com.tripwise.ai.ui.viewmodels

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.tripwise.ai.data.local.LocalExpenseEntity
import com.tripwise.ai.data.model.TripPreferencesRequest
import com.tripwise.ai.data.repository.TripRepository
import kotlinx.coroutines.Job
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

data class ExpenseTrackerUiState(
    val tripLocalId: Long = 0L,
    val serverTripId: Int? = null,
    val estimatedTotalPaise: Long = 0L,
    val travelerCount: Int = 1,
    val expenses: List<LocalExpenseEntity> = emptyList(),
    val isLoading: Boolean = false,
    val errorMessage: String? = null,
    val statusMessage: String? = null
) {
    val actualTotalPaise: Long get() = expenses.sumOf { it.amountPaise }
    val variancePaise: Long get() = estimatedTotalPaise - actualTotalPaise
    val actualPerPersonPaise: Long get() = actualTotalPaise / travelerCount.coerceAtLeast(1)
    val categoryTotalsPaise: Map<String, Long>
        get() = expenses.groupBy { it.category }.mapValues { (_, list) -> list.sumOf { it.amountPaise } }
    val balancesPaise: Map<String, Long>
        get() {
            val paid = mutableMapOf<String, Long>()
            val owed = mutableMapOf<String, Long>()
            for (e in expenses) {
                val payer = e.paidBy.ifBlank { "Self" }
                paid[payer] = (paid[payer] ?: 0L) + e.amountPaise
                val split = if (e.isShared) e.splitAmongCount.coerceAtLeast(1) else 1
                val share = (e.amountPaise + split - 1) / split
                owed[payer] = (owed[payer] ?: 0L) + share
            }
            return (paid.keys + owed.keys).sorted().associateWith { person ->
                (paid[person] ?: 0L) - (owed[person] ?: 0L)
            }
        }
}

class ExpenseTrackerViewModel(
    private val repository: TripRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow(ExpenseTrackerUiState())
    val uiState: StateFlow<ExpenseTrackerUiState> = _uiState.asStateFlow()

    private var observeJob: Job? = null

    fun bindTrip(
        tripLocalId: Long,
        destinationId: Int,
        preferences: TripPreferencesRequest
    ) {
        observeJob?.cancel()
        viewModelScope.launch {
            _uiState.value = _uiState.value.copy(
                tripLocalId = tripLocalId,
                travelerCount = preferences.travelerCount.coerceAtLeast(1),
                estimatedTotalPaise = (preferences.budgetAmount * 100).toLong() *
                    if (preferences.budgetBasis == "per_person") preferences.travelerCount else 1,
                isLoading = true,
                errorMessage = null
            )

            val savedTrip = repository.getLatestTripForDestination(destinationId)
            val resolvedLocalId = if (tripLocalId > 0L) tripLocalId else (savedTrip?.id ?: destinationId.toLong())
            val resolvedServerId = savedTrip?.serverTripId

            // Fetch deterministic backend budget estimate if reachable
            val remoteBudget = repository.getBudgetBreakdown(destinationId, preferences).getOrNull()
            _uiState.value = _uiState.value.copy(
                tripLocalId = resolvedLocalId,
                serverTripId = resolvedServerId,
                estimatedTotalPaise = remoteBudget?.totalCostPaise ?: _uiState.value.estimatedTotalPaise,
                isLoading = false
            )

            observeJob = launch {
                repository.getLocalExpenses(resolvedLocalId).collect { list ->
                    _uiState.value = _uiState.value.copy(expenses = list)
                }
            }
        }
    }

    fun addExpense(
        title: String,
        category: String,
        amountInrText: String,
        paidBy: String,
        isShared: Boolean,
        splitAmongCount: Int
    ): Boolean {
        val amountInr = amountInrText.toDoubleOrNull()
        if (title.isBlank() || amountInr == null || amountInr <= 0.0) {
            _uiState.value = _uiState.value.copy(errorMessage = "Enter a valid title and positive amount.")
            return false
        }
        val state = _uiState.value
        val paise = (amountInr * 100).toLong()
        viewModelScope.launch {
            repository.addExpenseOfflineFirst(
                tripLocalId = state.tripLocalId,
                serverTripId = state.serverTripId,
                expense = LocalExpenseEntity(
                    tripLocalId = state.tripLocalId,
                    category = category,
                    title = title.trim(),
                    amountPaise = paise,
                    paidBy = paidBy.trim().ifBlank { "Self" },
                    splitAmongCount = if (isShared) splitAmongCount.coerceAtLeast(1) else 1,
                    isShared = isShared
                )
            )
            _uiState.value = _uiState.value.copy(
                errorMessage = null,
                statusMessage = if (state.serverTripId != null) "Saved & syncing" else "Saved offline on device"
            )
        }
        return true
    }

    fun editExpense(
        existing: LocalExpenseEntity,
        title: String,
        category: String,
        amountInrText: String,
        paidBy: String,
        isShared: Boolean,
        splitAmongCount: Int
    ): Boolean {
        val amountInr = amountInrText.toDoubleOrNull()
        if (title.isBlank() || amountInr == null || amountInr <= 0.0) {
            _uiState.value = _uiState.value.copy(errorMessage = "Enter a valid title and positive amount.")
            return false
        }
        viewModelScope.launch {
            repository.updateLocalExpense(
                existing.copy(
                    title = title.trim(),
                    category = category,
                    amountPaise = (amountInr * 100).toLong(),
                    paidBy = paidBy.trim().ifBlank { "Self" },
                    splitAmongCount = if (isShared) splitAmongCount.coerceAtLeast(1) else 1,
                    isShared = isShared,
                    syncStatus = "pending"
                )
            )
            _uiState.value = _uiState.value.copy(errorMessage = null, statusMessage = "Expense updated")
        }
        return true
    }

    fun deleteExpense(expense: LocalExpenseEntity) {
        viewModelScope.launch {
            repository.deleteExpenseOfflineFirst(expense, _uiState.value.serverTripId)
            _uiState.value = _uiState.value.copy(statusMessage = "Expense deleted")
        }
    }

    fun syncPending() {
        val serverId = _uiState.value.serverTripId ?: run {
            _uiState.value = _uiState.value.copy(
                statusMessage = "Stored offline locally (save & sync trip to enable cloud sync)."
            )
            return
        }
        viewModelScope.launch {
            val count = repository.syncPendingExpensesForTrip(_uiState.value.tripLocalId, serverId)
            _uiState.value = _uiState.value.copy(
                statusMessage = if (count > 0) "Synced $count expense(s)." else "All expenses up to date."
            )
        }
    }

    fun clearStatusMessage() {
        _uiState.value = _uiState.value.copy(statusMessage = null, errorMessage = null)
    }
}
