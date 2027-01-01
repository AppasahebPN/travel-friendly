package com.tripwise.ai.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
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
import com.tripwise.ai.data.model.DestinationBrief
import com.tripwise.ai.theme.*
import com.tripwise.ai.ui.viewmodels.HomeUiState
import com.tripwise.ai.ui.viewmodels.HomeViewModel

@Composable
fun HomeScreen(
    viewModel: HomeViewModel,
    onPlanTripClick: () -> Unit,
    onExploreClick: () -> Unit,
    onDestinationClick: (Int) -> Unit,
    onHiddenGemsClick: () -> Unit,
    onSavedTripsClick: () -> Unit,
    onProfileClick: () -> Unit
) {
    val uiState by viewModel.uiState.collectAsState()
    val selectedOrigin by viewModel.selectedOrigin.collectAsState()

    var selectedTab by remember { mutableIntStateOf(0) }

    Scaffold(
        topBar = {
            TripWiseTopBar(
                title = "TripWise AI",
                actions = {
                    IconButton(onClick = onProfileClick) {
                        Icon(
                            imageVector = Icons.Default.AccountCircle,
                            contentDescription = "Profile",
                            tint = WarmSandSurface
                        )
                    }
                }
            )
        },
        bottomBar = {
            NavigationBar(
                containerColor = MaterialTheme.colorScheme.surface,
                tonalElevation = 8.dp
            ) {
                NavigationBarItem(
                    selected = selectedTab == 0,
                    onClick = { selectedTab = 0 },
                    icon = { Icon(Icons.Default.Home, contentDescription = "Home") },
                    label = { Text("Home") },
                    colors = NavigationBarItemDefaults.colors(
                        selectedIconColor = ForestGreenPrimary,
                        indicatorColor = SageLight
                    )
                )
                NavigationBarItem(
                    selected = selectedTab == 1,
                    onClick = {
                        selectedTab = 1
                        onExploreClick()
                    },
                    icon = { Icon(Icons.Default.Search, contentDescription = "Explore") },
                    label = { Text("Explore") },
                    colors = NavigationBarItemDefaults.colors(
                        selectedIconColor = ForestGreenPrimary,
                        indicatorColor = SageLight
                    )
                )
                NavigationBarItem(
                    selected = selectedTab == 2,
                    onClick = {
                        selectedTab = 2
                        onSavedTripsClick()
                    },
                    icon = { Icon(Icons.Default.Bookmark, contentDescription = "Saved") },
                    label = { Text("Saved") },
                    colors = NavigationBarItemDefaults.colors(
                        selectedIconColor = ForestGreenPrimary,
                        indicatorColor = SageLight
                    )
                )
                NavigationBarItem(
                    selected = selectedTab == 3,
                    onClick = {
                        selectedTab = 3
                        onProfileClick()
                    },
                    icon = { Icon(Icons.Default.Person, contentDescription = "Profile") },
                    label = { Text("Profile") },
                    colors = NavigationBarItemDefaults.colors(
                        selectedIconColor = ForestGreenPrimary,
                        indicatorColor = SageLight
                    )
                )
            }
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
                LazyColumn(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(padding)
                        .padding(horizontal = Dimens.SpaceMedium),
                    verticalArrangement = Arrangement.spacedBy(Dimens.SpaceLarge)
                ) {
                    // Hero Banner
                    item {
                        Spacer(modifier = Modifier.height(Dimens.SpaceSmall))
                        HomeHeroBanner(
                            originCity = selectedOrigin,
                            onPlanClick = onPlanTripClick
                        )
                    }

                    // Origin City Selector
                    item {
                        OriginSelectorRow(
                            selectedCity = selectedOrigin,
                            onCitySelected = { viewModel.selectOrigin(it) }
                        )
                    }

                    // Popular Destinations
                    item {
                        SectionHeader(
                            title = "Popular Destinations",
                            subtitle = "Top picks fitting student and budget groups"
                        )
                        LazyRow(
                            horizontalArrangement = Arrangement.spacedBy(Dimens.SpaceMedium)
                        ) {
                            items(state.popularDestinations) { dest ->
                                DestinationCardItem(dest = dest, onClick = { onDestinationClick(dest.id) })
                            }
                        }
                    }

                    // Seasonal Destinations
                    item {
                        SectionHeader(
                            title = "Seasonal Highlights",
                            subtitle = "Prime weather and optimal road conditions now"
                        )
                        LazyRow(
                            horizontalArrangement = Arrangement.spacedBy(Dimens.SpaceMedium)
                        ) {
                            items(state.seasonalDestinations) { dest ->
                                DestinationCardItem(dest = dest, onClick = { onDestinationClick(dest.id) })
                            }
                        }
                    }

                    // Hidden Gems
                    item {
                        SectionHeader(
                            title = "Untapped Hidden Gems",
                            subtitle = "Off-the-beaten-path with low crowd levels",
                            actionText = "See All",
                            onActionClick = onHiddenGemsClick
                        )
                        Column(
                            verticalArrangement = Arrangement.spacedBy(Dimens.SpaceSmall)
                        ) {
                            state.hiddenGems.take(3).forEach { gem ->
                                HiddenGemListItem(dest = gem, onClick = { onDestinationClick(gem.id) })
                            }
                        }
                    }

                    // Legal & Info Disclaimer
                    item {
                        Box(
                            modifier = Modifier
                                .fillMaxWidth()
                                .background(ChipBackground, RoundedCornerShape(12.dp))
                                .padding(Dimens.SpaceMedium)
                        ) {
                            Text(
                                text = state.config?.legalDisclaimer
                                    ?: "All costs are verified estimates. Booking transactions occur on official partner portals.",
                                style = MaterialTheme.typography.bodySmall.copy(
                                    color = TextSecondaryMuted,
                                    fontSize = 11.sp
                                )
                            )
                        }
                        Spacer(modifier = Modifier.height(Dimens.SpaceMedium))
                    }
                }
            }
        }
    }
}

@Composable
fun HomeHeroBanner(
    originCity: String,
    onPlanClick: () -> Unit
) {
    Card(
        shape = RoundedCornerShape(Dimens.CardCornerRadius),
        colors = CardDefaults.cardColors(containerColor = ForestGreenPrimary),
        elevation = CardDefaults.cardElevation(defaultElevation = 4.dp),
        modifier = Modifier.fillMaxWidth()
    ) {
        Column(
            modifier = Modifier.padding(Dimens.SpaceLarge),
            verticalArrangement = Arrangement.spacedBy(Dimens.SpaceMedium)
        ) {
            Text(
                text = "Where will your budget take you?",
                style = MaterialTheme.typography.titleLarge.copy(
                    color = WarmSandSurface,
                    fontWeight = FontWeight.Bold,
                    fontSize = 22.sp
                )
            )
            Text(
                text = "From $originCity • Calculate realistic costs for trains, homestays & state entry fees.",
                style = MaterialTheme.typography.bodyMedium.copy(color = SageLight)
            )
            Button(
                onClick = onPlanClick,
                shape = RoundedCornerShape(Dimens.ButtonCornerRadius),
                colors = ButtonDefaults.buttonColors(containerColor = GoldAccent)
            ) {
                Icon(
                    imageVector = Icons.Default.Explore,
                    contentDescription = null,
                    tint = TextPrimaryDark,
                    modifier = Modifier.size(18.dp)
                )
                Spacer(modifier = Modifier.width(8.dp))
                Text(
                    text = "Plan a Trip",
                    style = MaterialTheme.typography.titleMedium.copy(
                        color = TextPrimaryDark,
                        fontWeight = FontWeight.Bold
                    )
                )
            }
        }
    }
}

@Composable
fun OriginSelectorRow(
    selectedCity: String,
    onCitySelected: (String) -> Unit
) {
    val cities = listOf("New Delhi", "Bengaluru", "Mumbai", "Kolkata", "Chennai", "Jaipur")
    Column {
        Text(
            text = "Starting from:",
            style = MaterialTheme.typography.labelSmall.copy(fontWeight = FontWeight.Bold)
        )
        Spacer(modifier = Modifier.height(4.dp))
        LazyRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            items(cities) { city ->
                val isSelected = city == selectedCity
                FilterChip(
                    selected = isSelected,
                    onClick = { onCitySelected(city) },
                    label = { Text(city) },
                    colors = FilterChipDefaults.filterChipColors(
                        selectedContainerColor = SageLight,
                        selectedLabelColor = ForestGreenPrimary
                    )
                )
            }
        }
    }
}

@Composable
fun DestinationCardItem(
    dest: DestinationBrief,
    onClick: () -> Unit
) {
    Card(
        shape = RoundedCornerShape(Dimens.CardCornerRadius),
        colors = CardDefaults.cardColors(containerColor = WarmSandSurface),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp),
        modifier = Modifier
            .width(220.dp)
            .clickable(onClick = onClick)
    ) {
        Column(modifier = Modifier.padding(Dimens.SpaceMedium)) {
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(110.dp)
                    .clip(RoundedCornerShape(10.dp))
                    .background(SageLight),
                contentAlignment = Alignment.Center
            ) {
                Icon(
                    imageVector = Icons.Default.TravelExplore,
                    contentDescription = null,
                    tint = ForestGreenPrimary,
                    modifier = Modifier.size(42.dp)
                )
                if (dest.isHiddenGem) {
                    Box(
                        modifier = Modifier
                            .align(Alignment.TopEnd)
                            .padding(6.dp)
                    ) {
                        HiddenGemBadge()
                    }
                }
            }
            Spacer(modifier = Modifier.height(Dimens.SpaceSmall))
            Text(
                text = dest.name,
                style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold)
            )
            Text(
                text = "${dest.state} • ${dest.averageRecommendedDays} Days",
                style = MaterialTheme.typography.bodySmall.copy(color = TextSecondaryMuted)
            )
        }
    }
}

@Composable
fun HiddenGemListItem(
    dest: DestinationBrief,
    onClick: () -> Unit
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(Dimens.CardCornerRadius))
            .background(WarmSandSurface)
            .clickable(onClick = onClick)
            .padding(Dimens.SpaceMedium),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Box(
            modifier = Modifier
                .size(48.dp)
                .background(GoldAccent.copy(alpha = 0.2f), RoundedCornerShape(10.dp)),
            contentAlignment = Alignment.Center
        ) {
            Icon(Icons.Default.Diamond, contentDescription = null, tint = GoldAccent)
        }
        Spacer(modifier = Modifier.width(Dimens.SpaceMedium))
        Column(modifier = Modifier.weight(1f)) {
            Text(
                text = dest.name,
                style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold),
                color = MaterialTheme.colorScheme.onSurface
            )
            Text(
                text = "${dest.state} • ${dest.destinationType.replaceFirstChar { it.uppercase() }}",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
        }
        Icon(
            imageVector = Icons.Default.ChevronRight,
            contentDescription = null,
            tint = TextTertiaryLight
        )
    }
}
