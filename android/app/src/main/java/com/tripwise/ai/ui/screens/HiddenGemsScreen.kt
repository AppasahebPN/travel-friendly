package com.tripwise.ai.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ChevronRight
import androidx.compose.material.icons.filled.Diamond
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.tripwise.ai.components.*
import com.tripwise.ai.data.model.DestinationBrief
import com.tripwise.ai.theme.*
import com.tripwise.ai.ui.viewmodels.HomeUiState
import com.tripwise.ai.ui.viewmodels.HomeViewModel

@Composable
fun HiddenGemsScreen(
    viewModel: HomeViewModel,
    onNavigateBack: () -> Unit,
    onDestinationClick: (Int) -> Unit
) {
    val uiState by viewModel.uiState.collectAsState()

    Scaffold(
        topBar = {
            TripWiseTopBar(
                title = "Hidden Gems of India",
                canNavigateBack = true,
                onNavigateBack = onNavigateBack
            )
        },
        containerColor = MaterialTheme.colorScheme.background
    ) { padding ->
        when (val state = uiState) {
            is HomeUiState.Loading -> LoadingView(modifier = Modifier.padding(padding))
            is HomeUiState.Error -> ErrorView(
                message = state.message,
                onRetry = { viewModel.loadHomeData() },
                modifier = Modifier.padding(padding)
            )
            is HomeUiState.Success -> {
                val gems = state.hiddenGems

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
                            text = "Unspoiled & Quiet Destinations",
                            style = MaterialTheme.typography.titleLarge.copy(
                                fontWeight = FontWeight.Bold,
                                color = ForestGreenPrimary
                            )
                        )
                        Text(
                            text = "Curated places with low footfall, pristine nature, and rich regional heritage.",
                            style = MaterialTheme.typography.bodySmall.copy(color = TextSecondaryMuted)
                        )
                    }

                    items(gems) { gem ->
                        HiddenGemFullCard(gem = gem, onClick = { onDestinationClick(gem.id) })
                    }

                    item {
                        Box(
                            modifier = Modifier
                                .fillMaxWidth()
                                .background(ChipBackground, RoundedCornerShape(10.dp))
                                .padding(Dimens.SpaceMedium)
                        ) {
                            Text(
                                text = "Crowd Data Notice: Crowd estimates are based on historical seasonal traveler patterns. We never present unverified synthetic estimates as live sensor measurements.",
                                style = MaterialTheme.typography.bodySmall.copy(
                                    color = TextSecondaryMuted,
                                    fontSize = 11.sp
                                )
                            )
                        }
                        Spacer(modifier = Modifier.height(Dimens.SpaceLarge))
                    }
                }
            }
        }
    }
}

@Composable
fun HiddenGemFullCard(
    gem: DestinationBrief,
    onClick: () -> Unit
) {
    Card(
        shape = RoundedCornerShape(Dimens.CardCornerRadius),
        colors = CardDefaults.cardColors(containerColor = WarmSandSurface),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp),
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onClick)
    ) {
        Column(modifier = Modifier.padding(Dimens.SpaceMedium)) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Box(
                        modifier = Modifier
                            .size(40.dp)
                            .background(GoldAccent.copy(alpha = 0.2f), RoundedCornerShape(10.dp)),
                        contentAlignment = Alignment.Center
                    ) {
                        Icon(Icons.Default.Diamond, contentDescription = null, tint = GoldAccent)
                    }
                    Spacer(modifier = Modifier.width(Dimens.SpaceSmall))
                    Column {
                        Text(
                            text = gem.name,
                            style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold)
                        )
                        Text(
                            text = "${gem.state} • ${gem.destinationType.replaceFirstChar { it.uppercase() }}",
                            style = MaterialTheme.typography.bodySmall.copy(color = TextSecondaryMuted)
                        )
                    }
                }
                HiddenGemBadge()
            }

            Spacer(modifier = Modifier.height(Dimens.SpaceSmall))

            Text(
                text = gem.description,
                style = MaterialTheme.typography.bodyMedium.copy(color = TextPrimaryDark),
                maxLines = 3
            )

            Spacer(modifier = Modifier.height(Dimens.SpaceSmall))

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                DurationBadge(days = gem.averageRecommendedDays)
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(
                        text = "View details",
                        style = MaterialTheme.typography.labelMedium.copy(
                            color = ForestGreenPrimary,
                            fontWeight = FontWeight.Bold
                        )
                    )
                    Icon(
                        imageVector = Icons.Default.ChevronRight,
                        contentDescription = null,
                        tint = ForestGreenPrimary,
                        modifier = Modifier.size(16.dp)
                    )
                }
            }
        }
    }
}
