package com.tripwise.ai.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Lightbulb
import androidx.compose.material.icons.filled.Savings
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.tripwise.ai.components.*
import com.tripwise.ai.data.model.BudgetBreakdown
import com.tripwise.ai.data.model.CostLineItem
import com.tripwise.ai.data.model.TripPreferencesRequest
import com.tripwise.ai.theme.*
import com.tripwise.ai.ui.viewmodels.BudgetUiState
import com.tripwise.ai.ui.viewmodels.BudgetViewModel

@Composable
fun BudgetDashboardScreen(
    destinationId: Int,
    viewModel: BudgetViewModel,
    preferences: TripPreferencesRequest,
    onNavigateBack: () -> Unit,
    onOpenExpensesClick: (Int) -> Unit
) {
    val uiState by viewModel.uiState.collectAsState()

    LaunchedEffect(destinationId) {
        viewModel.loadBudget(destinationId, preferences)
    }

    Scaffold(
        topBar = {
            TripWiseTopBar(
                title = "Budget Dashboard",
                canNavigateBack = true,
                onNavigateBack = onNavigateBack
            )
        },
        containerColor = MaterialTheme.colorScheme.background
    ) { padding ->
        when (val state = uiState) {
            is BudgetUiState.Loading -> LoadingView(
                message = "Calculating deterministic line-item costs...",
                modifier = Modifier.padding(padding)
            )
            is BudgetUiState.Error -> ErrorView(
                message = state.message,
                onRetry = { viewModel.loadBudget(destinationId, preferences) },
                modifier = Modifier.padding(padding)
            )
            is BudgetUiState.Success -> {
                val budget = state.budget

                LazyColumn(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(padding)
                        .padding(horizontal = Dimens.SpaceMedium),
                    verticalArrangement = Arrangement.spacedBy(Dimens.SpaceLarge)
                ) {
                    // Summary Card
                    item {
                        Spacer(modifier = Modifier.height(Dimens.SpaceSmall))
                        BudgetSummaryCard(budget = budget)
                    }

                    // Cost-saving Mode Toggle Card
                    item {
                        CostSavingToggleCard(
                            isEnabled = state.isCostSavingModeEnabled,
                            onToggle = { viewModel.toggleCostSavingMode() },
                            suggestions = state.costSavingSuggestions
                        )
                    }

                    // Open Expense Tracker CTA
                    item {
                        Button(
                            onClick = { onOpenExpensesClick(destinationId) },
                            modifier = Modifier.fillMaxWidth(),
                            shape = RoundedCornerShape(Dimens.ButtonCornerRadius),
                            colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.primary)
                        ) {
                            Text("Track Actual Expenses vs Estimate")
                        }
                    }

                    // Category Breakdown Header
                    item {
                        SectionHeader(
                            title = "Cost Category Breakdown",
                            subtitle = "${budget.lineItems.size} verified expenses calculated deterministically"
                        )
                    }

                    // Line Items
                    items(budget.lineItems) { item ->
                        CostLineItemRow(item = item)
                    }

                    // Missing or Zero Cost Warnings
                    if (budget.missingCosts.isNotEmpty()) {
                        item {
                            Card(
                                shape = RoundedCornerShape(10.dp),
                                colors = CardDefaults.cardColors(containerColor = WarningAmber.copy(alpha = 0.1f)),
                                modifier = Modifier.fillMaxWidth()
                            ) {
                                Column(modifier = Modifier.padding(Dimens.SpaceMedium)) {
                                    Text(
                                        text = "Unverified / Zero Cost Items:",
                                        style = MaterialTheme.typography.titleMedium.copy(
                                            color = WarningAmber,
                                            fontWeight = FontWeight.Bold
                                        )
                                    )
                                    budget.missingCosts.forEach { mc ->
                                        Text(
                                            text = "• $mc",
                                            style = MaterialTheme.typography.bodySmall.copy(color = WarningAmber)
                                        )
                                    }
                                }
                            }
                        }
                    }

                    item {
                        Spacer(modifier = Modifier.height(Dimens.SpaceLarge))
                    }
                }
            }
        }
    }
}

@Composable
fun BudgetSummaryCard(budget: BudgetBreakdown) {
    val isOver = budget.isOverBudget
    val statusColor = if (isOver) ErrorRed else SuccessGreen

    Card(
        shape = RoundedCornerShape(Dimens.CardCornerRadius),
        colors = CardDefaults.cardColors(containerColor = WarmSandSurface),
        elevation = CardDefaults.cardElevation(defaultElevation = 4.dp),
        modifier = Modifier.fillMaxWidth()
    ) {
        Column(modifier = Modifier.padding(Dimens.SpaceLarge)) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = "Total Estimated Cost",
                    style = MaterialTheme.typography.titleMedium.copy(color = TextSecondaryMuted)
                )
                Box(
                    modifier = Modifier
                        .background(statusColor.copy(alpha = 0.15f), RoundedCornerShape(8.dp))
                        .padding(horizontal = 8.dp, vertical = 4.dp)
                ) {
                    Text(
                        text = if (isOver) "Over Budget" else "Within Budget",
                        style = MaterialTheme.typography.labelSmall.copy(
                            fontWeight = FontWeight.Bold,
                            color = statusColor
                        )
                    )
                }
            }

            Spacer(modifier = Modifier.height(Dimens.SpaceSmall))

            Text(
                text = budget.totalCostDisplay,
                style = MaterialTheme.typography.displayLarge.copy(
                    fontWeight = FontWeight.Bold,
                    fontSize = 32.sp,
                    color = ForestGreenPrimary
                )
            )

            Spacer(modifier = Modifier.height(Dimens.SpaceMedium))
            HorizontalDivider(color = BorderSubtle)
            Spacer(modifier = Modifier.height(Dimens.SpaceMedium))

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Column {
                    Text(
                        text = "Per Person",
                        style = MaterialTheme.typography.labelSmall.copy(color = TextSecondaryMuted)
                    )
                    Text(
                        text = budget.perPersonCostDisplay,
                        style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold)
                    )
                }
                Column {
                    Text(
                        text = "Budget Limit",
                        style = MaterialTheme.typography.labelSmall.copy(color = TextSecondaryMuted)
                    )
                    Text(
                        text = budget.budgetLimitDisplay,
                        style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold)
                    )
                }
                Column {
                    Text(
                        text = if (isOver) "Overspend" else "Remaining",
                        style = MaterialTheme.typography.labelSmall.copy(color = TextSecondaryMuted)
                    )
                    Text(
                        text = budget.remainingDisplay,
                        style = MaterialTheme.typography.titleMedium.copy(
                            fontWeight = FontWeight.Bold,
                            color = statusColor
                        )
                    )
                }
            }
        }
    }
}

@Composable
fun CostSavingToggleCard(
    isEnabled: Boolean,
    onToggle: () -> Unit,
    suggestions: List<String>
) {
    Card(
        shape = RoundedCornerShape(Dimens.CardCornerRadius),
        colors = CardDefaults.cardColors(
            containerColor = if (isEnabled) SageLight else WarmSandSurface
        ),
        modifier = Modifier.fillMaxWidth()
    ) {
        Column(modifier = Modifier.padding(Dimens.SpaceMedium)) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(
                        imageVector = Icons.Default.Savings,
                        contentDescription = null,
                        tint = ForestGreenPrimary
                    )
                    Spacer(modifier = Modifier.width(Dimens.SpaceSmall))
                    Text(
                        text = "Cost-Saving Suggestions",
                        style = MaterialTheme.typography.titleMedium.copy(
                            fontWeight = FontWeight.Bold,
                            color = ForestGreenPrimary
                        )
                    )
                }
                Switch(
                    checked = isEnabled,
                    onCheckedChange = { onToggle() },
                    colors = SwitchDefaults.colors(checkedThumbColor = ForestGreenPrimary)
                )
            }

            if (isEnabled) {
                Spacer(modifier = Modifier.height(Dimens.SpaceSmall))
                suggestions.forEach { suggestion ->
                    Row(
                        modifier = Modifier.padding(vertical = 2.dp),
                        verticalAlignment = Alignment.Top
                    ) {
                        Icon(
                            imageVector = Icons.Default.Lightbulb,
                            contentDescription = null,
                            tint = GoldAccent,
                            modifier = Modifier
                                .size(16.dp)
                                .padding(top = 2.dp)
                        )
                        Spacer(modifier = Modifier.width(6.dp))
                        Text(
                            text = suggestion,
                            style = MaterialTheme.typography.bodySmall.copy(color = ForestGreenDark)
                        )
                    }
                }
            }
        }
    }
}

@Composable
fun CostLineItemRow(item: CostLineItem) {
    Card(
        shape = RoundedCornerShape(10.dp),
        colors = CardDefaults.cardColors(containerColor = WarmSandSurface),
        modifier = Modifier.fillMaxWidth()
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = Dimens.SpaceMedium, vertical = Dimens.SpaceSmall),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = item.label,
                    style = MaterialTheme.typography.bodyMedium.copy(fontWeight = FontWeight.SemiBold)
                )
                Text(
                    text = "${item.category.replaceFirstChar { it.uppercase() }} • Basis: ${item.costBasis.replace('_', ' ')}",
                    style = MaterialTheme.typography.bodySmall.copy(color = TextSecondaryMuted)
                )
            }
            Text(
                text = item.amountDisplay,
                style = MaterialTheme.typography.titleMedium.copy(
                    fontWeight = FontWeight.Bold,
                    color = ForestGreenPrimary
                )
            )
        }
    }
}
