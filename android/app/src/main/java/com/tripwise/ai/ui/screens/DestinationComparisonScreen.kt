package com.tripwise.ai.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.tripwise.ai.components.*
import com.tripwise.ai.theme.Dimens
import com.tripwise.ai.ui.viewmodels.ComparedDestinationEntry
import com.tripwise.ai.ui.viewmodels.ComparisonUiState
import com.tripwise.ai.ui.viewmodels.ComparisonViewModel

@Composable
fun DestinationComparisonScreen(
    ids: List<Int>,
    originCity: String,
    viewModel: ComparisonViewModel,
    onNavigateBack: () -> Unit,
    onDestinationClick: (Int) -> Unit
) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()

    LaunchedEffect(ids, originCity) {
        viewModel.loadComparison(ids, originCity)
    }

    Scaffold(
        topBar = {
            TripWiseTopBar(
                title = "Compare Destinations",
                canNavigateBack = true,
                onNavigateBack = onNavigateBack
            )
        },
        containerColor = MaterialTheme.colorScheme.background
    ) { padding ->
        when (val state = uiState) {
            is ComparisonUiState.Idle -> EmptyStateView(
                title = "Select Destinations",
                description = "Pick 2 or 3 destinations in Explore to compare costs, duration, weather, and stays.",
                modifier = Modifier.padding(padding)
            )
            is ComparisonUiState.Loading -> LoadingView(
                message = "Fetching comparison data from TripWise backend...",
                modifier = Modifier.padding(padding)
            )
            is ComparisonUiState.Error -> ErrorView(
                message = state.message,
                onRetry = { viewModel.loadComparison(ids, originCity) },
                modifier = Modifier.padding(padding)
            )
            is ComparisonUiState.Success -> {
                val entries = state.entries
                LazyColumn(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(padding)
                        .padding(horizontal = Dimens.SpaceMedium),
                    verticalArrangement = Arrangement.spacedBy(Dimens.SpaceMedium)
                ) {
                    item {
                        Spacer(modifier = Modifier.height(Dimens.SpaceSmall))
                        Text(
                            text = "Side-by-side Comparison (${entries.size} picks)",
                            style = MaterialTheme.typography.titleMedium,
                            fontWeight = FontWeight.Bold
                        )
                        Text(
                            text = "Transit & stay rates are sample estimates from $originCity.",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }

                    item {
                        LazyRow(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                            items(entries, key = { it.detail.id }) { entry ->
                                ComparisonColumnCard(
                                    entry = entry,
                                    onOpen = { onDestinationClick(entry.detail.id) }
                                )
                            }
                        }
                    }

                    item {
                        SectionHeader(title = "Quick Metric Table")
                        ComparisonRow("Daily Cost / Person", entries.map { formatInrFromPaise(it.detail.averageDailyBudgetPaise) })
                        ComparisonRow("Recommended Days", entries.map { "${it.detail.averageRecommendedDays} days" })
                        ComparisonRow("Cheapest Transit", entries.map {
                            it.cheapestTransport?.let { t -> "${t.transportType.uppercase()} (${t.priceDisplay})" } ?: "N/A"
                        })
                        ComparisonRow("Attractions Count", entries.map { "${it.detail.attractions.size} spots" })
                        ComparisonRow("Budget Stays From", entries.map {
                            val minStay = it.detail.accommodations.mapNotNull { a -> a.indicativePricePaise }.minOrNull()
                            minStay?.let { p -> "${formatInrFromPaise(p)}/night" } ?: "N/A"
                        })
                        ComparisonRow("Weather", entries.map {
                            it.weather?.let { w -> "${w.temperatureCelsius}°C • ${w.conditionDescription}" } ?: "Unavailable"
                        })
                        ComparisonRow("Activities", entries.map {
                            it.detail.tags.take(3).joinToString(", ").ifBlank { it.detail.destinationType }
                        })
                        Spacer(modifier = Modifier.height(Dimens.SpaceLarge))
                    }
                }
            }
        }
    }
}

@Composable
private fun ComparisonColumnCard(
    entry: ComparedDestinationEntry,
    onOpen: () -> Unit
) {
    val d = entry.detail
    Card(
        shape = RoundedCornerShape(Dimens.CardCornerRadius),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
        modifier = Modifier.width(230.dp)
    ) {
        Column(
            modifier = Modifier.padding(Dimens.SpaceMedium),
            verticalArrangement = Arrangement.spacedBy(6.dp)
        ) {
            Text(d.name, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
            Text("${d.state} • ${d.region ?: "India"}", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                DurationBadge(days = d.averageRecommendedDays)
                if (d.isHiddenGem) HiddenGemBadge()
            }
            PriceBadge(displayAmount = "${formatInrFromPaise(d.averageDailyBudgetPaise)}/day est.")
            Text(
                text = "Transit: ${entry.cheapestTransport?.priceDisplay ?: "Check routes"}",
                style = MaterialTheme.typography.bodySmall
            )
            Text(
                text = "Weather: ${entry.weather?.let { "${it.temperatureCelsius}°C" } ?: "Seasonal"}",
                style = MaterialTheme.typography.bodySmall
            )
            Text(
                text = "Attractions: ${d.attractions.size} • Stays: ${d.accommodations.size}",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
            Button(onClick = onOpen, modifier = Modifier.fillMaxWidth()) { Text("View Details") }
        }
    }
}

@Composable
private fun ComparisonRow(label: String, values: List<String>) {
    Card(
        shape = RoundedCornerShape(10.dp),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 4.dp)
    ) {
        Column(modifier = Modifier.padding(12.dp)) {
            Text(label, style = MaterialTheme.typography.labelLarge, fontWeight = FontWeight.Bold, color = MaterialTheme.colorScheme.primary)
            Spacer(modifier = Modifier.height(4.dp))
            Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                values.forEach { v ->
                    Text(
                        text = v,
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurface,
                        modifier = Modifier.weight(1f)
                    )
                }
            }
        }
    }
}
