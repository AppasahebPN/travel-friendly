package com.tripwise.ai.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.tripwise.ai.components.*
import com.tripwise.ai.data.local.LocalExpenseEntity
import com.tripwise.ai.data.model.TripPreferencesRequest
import com.tripwise.ai.theme.*
import com.tripwise.ai.ui.viewmodels.ExpenseTrackerViewModel

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun ExpenseTrackerScreen(
    destinationId: Int,
    tripLocalId: Long,
    preferences: TripPreferencesRequest,
    viewModel: ExpenseTrackerViewModel,
    onNavigateBack: () -> Unit
) {
    val state by viewModel.uiState.collectAsStateWithLifecycle()
    var showDialog by remember { mutableStateOf(false) }
    var editingExpense by remember { mutableStateOf<LocalExpenseEntity?>(null) }

    LaunchedEffect(tripLocalId, destinationId) {
        viewModel.bindTrip(tripLocalId, destinationId, preferences)
    }

    Scaffold(
        topBar = {
            TripWiseTopBar(
                title = "Expense Tracker",
                canNavigateBack = true,
                onNavigateBack = onNavigateBack,
                actions = {
                    IconButton(onClick = { viewModel.syncPending() }) {
                        Icon(Icons.Default.Sync, contentDescription = "Sync expenses", tint = WarmSandSurface)
                    }
                }
            )
        },
        floatingActionButton = {
            FloatingActionButton(
                onClick = {
                    editingExpense = null
                    showDialog = true
                },
                containerColor = MaterialTheme.colorScheme.primary,
                contentColor = MaterialTheme.colorScheme.onPrimary
            ) {
                Icon(Icons.Default.Add, contentDescription = "Add Expense")
            }
        },
        containerColor = MaterialTheme.colorScheme.background
    ) { padding ->
        LazyColumn(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(horizontal = Dimens.SpaceMedium),
            verticalArrangement = Arrangement.spacedBy(Dimens.SpaceMedium)
        ) {
            item {
                Spacer(modifier = Modifier.height(Dimens.SpaceSmall))
                val est = state.estimatedTotalPaise.coerceAtLeast(1L)
                val progress = (state.actualTotalPaise.toFloat() / est.toFloat()).coerceIn(0f, 1f)
                val over = state.variancePaise < 0

                Card(
                    shape = RoundedCornerShape(Dimens.CardCornerRadius),
                    colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface)
                ) {
                    Column(modifier = Modifier.padding(Dimens.SpaceMedium), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        Text("Estimated vs Actual Spending", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
                        LinearProgressIndicator(
                            progress = { progress },
                            color = if (over) ErrorRed else MaterialTheme.colorScheme.primary,
                            modifier = Modifier
                                .fillMaxWidth()
                                .height(8.dp)
                        )
                        Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                            Column {
                                Text("Actual", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                Text(formatInrFromPaise(state.actualTotalPaise), style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
                            }
                            Column {
                                Text("Estimated", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                Text(formatInrFromPaise(state.estimatedTotalPaise), style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
                            }
                            Column {
                                Text(if (over) "Over" else "Left", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                Text(
                                    formatSignedInrFromPaise(state.variancePaise),
                                    style = MaterialTheme.typography.titleMedium,
                                    fontWeight = FontWeight.Bold,
                                    color = if (over) ErrorRed else SuccessGreen
                                )
                            }
                        }
                        Text(
                            text = "Per person actual: ${formatInrFromPaise(state.actualPerPersonPaise)} (${state.travelerCount} traveler(s))",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
            }

            if (state.statusMessage != null) {
                item {
                    AssistChip(
                        onClick = { viewModel.clearStatusMessage() },
                        label = { Text(state.statusMessage!!) },
                        leadingIcon = { Icon(Icons.Default.CloudDone, contentDescription = null, modifier = Modifier.size(16.dp)) }
                    )
                }
            }

            if (state.balancesPaise.isNotEmpty()) {
                item {
                    Card(
                        shape = RoundedCornerShape(12.dp),
                        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
                    ) {
                        Column(modifier = Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                            Text("Group Split Balances", style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.Bold)
                            state.balancesPaise.forEach { (person, balance) ->
                                Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                                    Text(person, style = MaterialTheme.typography.bodySmall)
                                    Text(
                                        text = if (balance >= 0) "+${formatInrFromPaise(balance)}" else formatSignedInrFromPaise(balance),
                                        style = MaterialTheme.typography.bodySmall,
                                        fontWeight = FontWeight.Bold,
                                        color = if (balance >= 0) SuccessGreen else ErrorRed
                                    )
                                }
                            }
                        }
                    }
                }
            }

            item {
                SectionHeader(
                    title = "Recorded Expenses (${state.expenses.size})",
                    subtitle = "Saved offline immediately; synced when connected"
                )
            }

            if (state.expenses.isEmpty()) {
                item {
                    EmptyStateView(
                        title = "No expenses logged yet",
                        description = "Tap + to track food, transport, stays, and shared group costs.",
                        actionLabel = "Add First Expense",
                        onAction = {
                            editingExpense = null
                            showDialog = true
                        }
                    )
                }
            } else {
                items(state.expenses, key = { it.id }) { exp ->
                    Card(
                        shape = RoundedCornerShape(12.dp),
                        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Row(
                            modifier = Modifier
                                .fillMaxWidth()
                                .padding(12.dp),
                            horizontalArrangement = Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Column(modifier = Modifier.weight(1f)) {
                                Text(exp.title, style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.Bold)
                                Text(
                                    text = "${exp.category.replaceFirstChar { it.uppercase() }} • Paid by ${exp.paidBy} • ${if (exp.isShared) "Split ${exp.splitAmongCount}" else "Personal"}",
                                    style = MaterialTheme.typography.bodySmall,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                                Text(
                                    text = if (exp.syncStatus == "synced") "Synced" else "Offline / Pending sync",
                                    style = MaterialTheme.typography.labelSmall,
                                    color = if (exp.syncStatus == "synced") SuccessGreen else WarningAmber
                                )
                            }
                            Column(horizontalAlignment = Alignment.End) {
                                Text(formatInrFromPaise(exp.amountPaise), fontWeight = FontWeight.Bold, color = MaterialTheme.colorScheme.primary)
                                Row {
                                    IconButton(onClick = {
                                        editingExpense = exp
                                        showDialog = true
                                    }) { Icon(Icons.Default.Edit, contentDescription = "Edit", modifier = Modifier.size(18.dp)) }
                                    IconButton(onClick = { viewModel.deleteExpense(exp) }) {
                                        Icon(Icons.Default.DeleteOutline, contentDescription = "Delete", tint = ErrorRed, modifier = Modifier.size(18.dp))
                                    }
                                }
                            }
                        }
                    }
                }
            }
            item { Spacer(modifier = Modifier.height(80.dp)) }
        }
    }

    if (showDialog) {
        ExpenseEditorDialog(
            initial = editingExpense,
            defaultSplit = state.travelerCount,
            onDismiss = { showDialog = false },
            onSave = { title, category, amountText, paidBy, isShared, split ->
                val ok = if (editingExpense == null) {
                    viewModel.addExpense(title, category, amountText, paidBy, isShared, split)
                } else {
                    viewModel.editExpense(editingExpense!!, title, category, amountText, paidBy, isShared, split)
                }
                if (ok) showDialog = false
            }
        )
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun ExpenseEditorDialog(
    initial: LocalExpenseEntity?,
    defaultSplit: Int,
    onDismiss: () -> Unit,
    onSave: (String, String, String, String, Boolean, Int) -> Unit
) {
    val categories = listOf("food", "transport", "accommodation", "entry_fees", "shopping", "other")
    var title by remember { mutableStateOf(initial?.title ?: "") }
    var category by remember { mutableStateOf(initial?.category ?: "food") }
    var amount by remember { mutableStateOf(initial?.let { (it.amountPaise / 100.0).toString() } ?: "") }
    var paidBy by remember { mutableStateOf(initial?.paidBy ?: "Self") }
    var isShared by remember { mutableStateOf(initial?.isShared ?: true) }
    var splitCount by remember { mutableStateOf((initial?.splitAmongCount ?: defaultSplit).toString()) }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text(if (initial == null) "Add Expense" else "Edit Expense") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedTextField(value = title, onValueChange = { title = it }, label = { Text("Title") }, singleLine = true)
                OutlinedTextField(
                    value = amount,
                    onValueChange = { amount = it },
                    label = { Text("Amount (₹ INR)") },
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
                    singleLine = true
                )
                OutlinedTextField(value = paidBy, onValueChange = { paidBy = it }, label = { Text("Paid by") }, singleLine = true)
                FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    categories.forEach { cat ->
                        FilterChip(
                            selected = category == cat,
                            onClick = { category = cat },
                            label = { Text(cat.replace('_', ' ').replaceFirstChar { it.uppercase() }) }
                        )
                    }
                }
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.SpaceBetween, modifier = Modifier.fillMaxWidth()) {
                    Text("Shared group expense")
                    Switch(checked = isShared, onCheckedChange = { isShared = it })
                }
                if (isShared) {
                    OutlinedTextField(
                        value = splitCount,
                        onValueChange = { splitCount = it },
                        label = { Text("Split among people") },
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                        singleLine = true
                    )
                }
            }
        },
        confirmButton = {
            Button(onClick = {
                onSave(title, category, amount, paidBy, isShared, splitCount.toIntOrNull() ?: 1)
            }) { Text("Save") }
        },
        dismissButton = { TextButton(onClick = onDismiss) { Text("Cancel") } }
    )
}
