package com.tripwise.ai.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.tripwise.ai.components.*
import com.tripwise.ai.data.model.DestinationRecommendation
import com.tripwise.ai.theme.*
import com.tripwise.ai.ui.viewmodels.RecommendationsUiState
import com.tripwise.ai.ui.viewmodels.RecommendationsViewModel

@Composable
fun RecommendationsScreen(
    viewModel: RecommendationsViewModel,
    onNavigateBack: () -> Unit,
    onRetry: () -> Unit,
    onDestinationClick: (Int) -> Unit,
    onGenerateItineraryClick: (Int) -> Unit
) {
    val uiState by viewModel.uiState.collectAsState()

    Scaffold(
        topBar = {
            TripWiseTopBar(
                title = "Destination Matches",
                canNavigateBack = true,
                onNavigateBack = onNavigateBack
            )
        },
        containerColor = MaterialTheme.colorScheme.background
    ) { padding ->
        when (val state = uiState) {
            is RecommendationsUiState.Loading -> LoadingView(
                message = "Matching destinations to your budget and travel pace...",
                modifier = Modifier.padding(padding)
            )
            is RecommendationsUiState.Error -> ErrorView(
                message = state.message,
                onRetry = onRetry,
                modifier = Modifier.padding(padding)
            )
            is RecommendationsUiState.Success -> {
                Column(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(padding)
                        .padding(horizontal = Dimens.SpaceMedium)
                ) {
                    Spacer(modifier = Modifier.height(Dimens.SpaceSmall))

                    // Sort & Filter row
                    LazyRow(
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        item {
                            FilterChip(
                                selected = state.sortBy == "match",
                                onClick = { viewModel.setSortBy("match") },
                                label = { Text("Best Match") },
                                colors = FilterChipDefaults.filterChipColors(
                                    selectedContainerColor = SageLight,
                                    selectedLabelColor = ForestGreenPrimary
                                )
                            )
                        }
                        item {
                            FilterChip(
                                selected = state.sortBy == "price_low",
                                onClick = { viewModel.setSortBy("price_low") },
                                label = { Text("Price: Low to High") },
                                colors = FilterChipDefaults.filterChipColors(
                                    selectedContainerColor = SageLight,
                                    selectedLabelColor = ForestGreenPrimary
                                )
                            )
                        }
                    }

                    Spacer(modifier = Modifier.height(Dimens.SpaceMedium))

                    if (state.filteredRecommendations.isEmpty()) {
                        EmptyStateView(
                            title = "No Destinations Found",
                            description = "Try expanding your budget or adjusting your duration to see more matches."
                        )
                    } else {
                        LazyColumn(
                            verticalArrangement = Arrangement.spacedBy(Dimens.SpaceMedium),
                            modifier = Modifier.fillMaxSize()
                        ) {
                            items(state.filteredRecommendations) { rec ->
                                RecommendationCard(
                                    rec = rec,
                                    onViewDetail = { onDestinationClick(rec.destination.id) },
                                    onGenerateItinerary = { onGenerateItineraryClick(rec.destination.id) }
                                )
                            }
                            item {
                                Spacer(modifier = Modifier.height(Dimens.SpaceLarge))
                            }
                        }
                    }
                }
            }
            RecommendationsUiState.Idle -> {
                EmptyStateView(
                    title = "Set Your Preferences",
                    description = "Choose your starting city, budget, and travel days to get customized recommendations."
                )
            }
        }
    }
}

@Composable
fun RecommendationCard(
    rec: DestinationRecommendation,
    onViewDetail: () -> Unit,
    onGenerateItinerary: () -> Unit
) {
    val dest = rec.destination
    val scorePct = ((rec.score?.totalScore ?: 0.85) * 100).toInt()

    Card(
        shape = RoundedCornerShape(Dimens.CardCornerRadius),
        colors = CardDefaults.cardColors(containerColor = WarmSandSurface),
        elevation = CardDefaults.cardElevation(defaultElevation = 3.dp),
        modifier = Modifier.fillMaxWidth()
    ) {
        Column(modifier = Modifier.padding(Dimens.SpaceMedium)) {
            // Header: Title, State, Match score
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Column {
                    Text(
                        text = dest.name,
                        style = MaterialTheme.typography.titleLarge.copy(
                            fontWeight = FontWeight.Bold,
                            color = ForestGreenPrimary
                        )
                    )
                    Text(
                        text = "${dest.state} • ${dest.destinationType.replaceFirstChar { it.uppercase() }}",
                        style = MaterialTheme.typography.bodySmall.copy(color = TextSecondaryMuted)
                    )
                }
                Box(
                    modifier = Modifier
                        .background(SageLight, RoundedCornerShape(12.dp))
                        .padding(horizontal = 10.dp, vertical = 6.dp)
                ) {
                    Text(
                        text = "$scorePct% Match",
                        style = MaterialTheme.typography.labelLarge.copy(
                            fontWeight = FontWeight.Bold,
                            color = ForestGreenPrimary
                        )
                    )
                }
            }

            Spacer(modifier = Modifier.height(Dimens.SpaceSmall))

            // Badges row
            Row(
                horizontalArrangement = Arrangement.spacedBy(8.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                DurationBadge(days = dest.averageRecommendedDays)
                ConfidenceBadge(confidence = rec.priceConfidence)
                if (dest.isHiddenGem) {
                    HiddenGemBadge()
                }
            }

            Spacer(modifier = Modifier.height(Dimens.SpaceMedium))

            // Estimated Cost Callout
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(WarmSandBackground, RoundedCornerShape(10.dp))
                    .padding(Dimens.SpaceMedium),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Column {
                    Text(
                        text = "Estimated Cost",
                        style = MaterialTheme.typography.labelSmall.copy(color = TextSecondaryMuted)
                    )
                    Text(
                        text = "${formatInrFromPaise(rec.estimatedCostPerPersonPaise)} / person",
                        style = MaterialTheme.typography.titleLarge.copy(
                            fontWeight = FontWeight.Bold,
                            color = MaterialTheme.colorScheme.primary
                        )
                    )
                }
                Text(
                    text = "Includes transport, stay & entry",
                    style = MaterialTheme.typography.labelSmall.copy(color = TextSecondaryMuted),
                    fontSize = 10.sp
                )
            }

            Spacer(modifier = Modifier.height(Dimens.SpaceSmall))

            // Match Reason
            Text(
                text = "Why you'll love it: ${rec.matchReason}",
                style = MaterialTheme.typography.bodyMedium.copy(color = TextPrimaryDark)
            )

            // Warnings if any
            if (rec.warnings.isNotEmpty()) {
                Spacer(modifier = Modifier.height(Dimens.SpaceSmall))
                rec.warnings.forEach { warning ->
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Icon(
                            imageVector = Icons.Default.Warning,
                            contentDescription = null,
                            tint = WarningAmber,
                            modifier = Modifier.size(16.dp)
                        )
                        Spacer(modifier = Modifier.width(4.dp))
                        Text(
                            text = warning,
                            style = MaterialTheme.typography.bodySmall.copy(
                                color = WarningAmber,
                                fontSize = 11.sp
                            )
                        )
                    }
                }
            }

            Spacer(modifier = Modifier.height(Dimens.SpaceMedium))

            // Action Buttons
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(Dimens.SpaceSmall)
            ) {
                OutlinedButton(
                    onClick = onViewDetail,
                    modifier = Modifier.weight(1f),
                    shape = RoundedCornerShape(Dimens.ButtonCornerRadius)
                ) {
                    Text("Explore")
                }
                Button(
                    onClick = onGenerateItinerary,
                    modifier = Modifier.weight(1f),
                    shape = RoundedCornerShape(Dimens.ButtonCornerRadius),
                    colors = ButtonDefaults.buttonColors(containerColor = ForestGreenPrimary)
                ) {
                    Text("Plan Trip")
                }
            }
        }
    }
}
