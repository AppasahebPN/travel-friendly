package com.tripwise.ai.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.tripwise.ai.components.*
import com.tripwise.ai.data.model.ActivityOut
import com.tripwise.ai.data.model.ItineraryDayPlanOut
import com.tripwise.ai.data.model.MealBreakOut
import com.tripwise.ai.data.model.TripPreferencesRequest
import com.tripwise.ai.theme.*
import com.tripwise.ai.ui.viewmodels.ItineraryUiState
import com.tripwise.ai.ui.viewmodels.ItineraryViewModel

@Composable
fun ItineraryScreen(
    destinationId: Int,
    preferences: TripPreferencesRequest,
    viewModel: ItineraryViewModel,
    onNavigateBack: () -> Unit,
    onViewBudgetClick: (Int) -> Unit,
    onViewMapClick: (Int) -> Unit,
    onAskAiClick: (Int) -> Unit,
    onOpenExpensesClick: (Int) -> Unit
) {
    val uiState by viewModel.uiState.collectAsState()
    var selectedDayIndex by remember { mutableIntStateOf(0) }

    LaunchedEffect(destinationId, preferences) {
        viewModel.loadItinerary(
            destinationId = destinationId,
            originCity = preferences.originCity,
            durationDays = preferences.durationDays,
            travelerCount = preferences.travelerCount,
            budgetAmount = preferences.budgetAmount,
            pace = preferences.travelPace
        )
    }

    Scaffold(
        topBar = {
            TripWiseTopBar(
                title = "Trip Itinerary",
                canNavigateBack = true,
                onNavigateBack = onNavigateBack,
                actions = {
                    IconButton(onClick = { onViewMapClick(destinationId) }) {
                        Icon(Icons.Default.Map, contentDescription = "Trip Map", tint = WarmSandSurface)
                    }
                    IconButton(onClick = { onAskAiClick(destinationId) }) {
                        Icon(Icons.Default.AutoAwesome, contentDescription = "AI Assistant", tint = GoldAccent)
                    }
                    IconButton(onClick = { viewModel.saveTrip() }) {
                        Icon(
                            imageVector = Icons.Default.BookmarkAdd,
                            contentDescription = "Save Trip",
                            tint = WarmSandSurface
                        )
                    }
                }
            )
        },
        containerColor = MaterialTheme.colorScheme.background
    ) { padding ->
        when (val state = uiState) {
            is ItineraryUiState.Loading -> LoadingView(
                message = "Clustering nearby attractions and optimizing travel times...",
                modifier = Modifier.padding(padding)
            )
            is ItineraryUiState.Error -> ErrorView(
                message = state.message,
                onRetry = { viewModel.loadItinerary(destinationId) },
                modifier = Modifier.padding(padding)
            )
            is ItineraryUiState.Success -> {
                val itin = state.itinerary
                val days = itin.days

                Column(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(padding)
                        .padding(horizontal = Dimens.SpaceMedium)
                ) {
                    Spacer(modifier = Modifier.height(Dimens.SpaceSmall))

                    // Saved feedback snackbar / banner
                    if (state.saveSuccessMessage != null) {
                        Box(
                            modifier = Modifier
                                .fillMaxWidth()
                                .background(SuccessGreen, RoundedCornerShape(8.dp))
                                .padding(Dimens.SpaceSmall),
                            contentAlignment = Alignment.Center
                        ) {
                            Text(
                                text = state.saveSuccessMessage,
                                style = MaterialTheme.typography.bodyMedium.copy(
                                    color = WarmSandSurface,
                                    fontWeight = FontWeight.Bold
                                )
                            )
                        }
                        Spacer(modifier = Modifier.height(Dimens.SpaceSmall))
                    }

                    // Total Spend Banner
                    Card(
                        shape = RoundedCornerShape(Dimens.CardCornerRadius),
                        colors = CardDefaults.cardColors(containerColor = WarmSandSurface),
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Row(
                            modifier = Modifier
                                .fillMaxWidth()
                                .padding(Dimens.SpaceMedium),
                            horizontalArrangement = Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Column {
                                Text(
                                    text = itin.destinationName,
                                    style = MaterialTheme.typography.titleLarge.copy(
                                        fontWeight = FontWeight.Bold,
                                        color = ForestGreenPrimary
                                    )
                                )
                                Text(
                                    text = "${itin.durationDays} Days • ${itin.travelerCount} Travelers • ${itin.pace.replaceFirstChar { it.uppercase() }} Pace",
                                    style = MaterialTheme.typography.bodySmall.copy(color = TextSecondaryMuted)
                                )
                            }
                            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                                OutlinedButton(
                                    onClick = { onOpenExpensesClick(itin.destinationId) },
                                    shape = RoundedCornerShape(Dimens.ButtonCornerRadius)
                                ) {
                                    Text("Expenses")
                                }
                                OutlinedButton(
                                    onClick = { onViewBudgetClick(itin.destinationId) },
                                    shape = RoundedCornerShape(Dimens.ButtonCornerRadius)
                                ) {
                                    Text("Budget")
                                }
                            }
                        }
                    }

                    Spacer(modifier = Modifier.height(Dimens.SpaceMedium))

                    // Day Tabs
                    if (days.isNotEmpty()) {
                        ScrollableTabRow(
                            selectedTabIndex = selectedDayIndex.coerceIn(0, days.size - 1),
                            containerColor = WarmSandBackground,
                            contentColor = ForestGreenPrimary,
                            edgePadding = 0.dp
                        ) {
                            days.forEachIndexed { index, day ->
                                Tab(
                                    selected = selectedDayIndex == index,
                                    onClick = { selectedDayIndex = index },
                                    text = {
                                        Text(
                                            text = "Day ${day.dayNumber}",
                                            fontWeight = if (selectedDayIndex == index) FontWeight.Bold else FontWeight.Normal
                                        )
                                    }
                                )
                            }
                        }

                        Spacer(modifier = Modifier.height(Dimens.SpaceSmall))

                        val activeDay = days[selectedDayIndex.coerceIn(0, days.size - 1)]

                        // Day Plan List
                        LazyColumn(
                            verticalArrangement = Arrangement.spacedBy(Dimens.SpaceMedium),
                            modifier = Modifier.fillMaxSize()
                        ) {
                            item {
                                DayOverviewHeader(day = activeDay)
                            }

                            // Activities
                            items(activeDay.activities) { act ->
                                ActivityTimelineCard(
                                    activity = act,
                                    onRemove = {
                                        viewModel.removeActivityFromDay(activeDay.dayNumber, act.id)
                                    }
                                )
                            }

                            // Meals
                            item {
                                SectionHeader(title = "Local Meal Recommendations")
                            }

                            items(activeDay.mealBreaks) { meal ->
                                MealBreakCard(meal = meal)
                            }

                            item {
                                Spacer(modifier = Modifier.height(Dimens.SpaceLarge))
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
fun DayOverviewHeader(day: ItineraryDayPlanOut) {
    Card(
        shape = RoundedCornerShape(12.dp),
        colors = CardDefaults.cardColors(containerColor = SageLight),
        modifier = Modifier.fillMaxWidth()
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(Dimens.SpaceMedium),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column {
                Text(
                    text = day.title,
                    style = MaterialTheme.typography.titleMedium.copy(
                        fontWeight = FontWeight.Bold,
                        color = ForestGreenPrimary
                    )
                )
                Text(
                    text = "Travel: ~${day.dailyDistanceKm} km (${day.dailyTravelTimeMinutes} mins)",
                    style = MaterialTheme.typography.bodySmall.copy(color = ForestGreenDark)
                )
            }
            PriceBadge(displayAmount = day.dailySpendDisplay)
        }
    }
}

@Composable
fun ActivityTimelineCard(
    activity: ActivityOut,
    onRemove: () -> Unit
) {
    Card(
        shape = RoundedCornerShape(12.dp),
        colors = CardDefaults.cardColors(containerColor = WarmSandSurface),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp),
        modifier = Modifier.fillMaxWidth()
    ) {
        Column(modifier = Modifier.padding(Dimens.SpaceMedium)) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.Top
            ) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Box(
                        modifier = Modifier
                            .background(SageLight, RoundedCornerShape(8.dp))
                            .padding(horizontal = 8.dp, vertical = 4.dp)
                    ) {
                        Text(
                            text = "${activity.startTime} - ${activity.endTime}",
                            style = MaterialTheme.typography.labelSmall.copy(
                                fontWeight = FontWeight.Bold,
                                color = ForestGreenPrimary
                            )
                        )
                    }
                }
                IconButton(onClick = onRemove, modifier = Modifier.size(24.dp)) {
                    Icon(
                        imageVector = Icons.Default.Close,
                        contentDescription = "Remove activity",
                        tint = TextTertiaryLight
                    )
                }
            }

            Spacer(modifier = Modifier.height(Dimens.SpaceSmall))

            Text(
                text = activity.name,
                style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold)
            )
            Text(
                text = activity.description,
                style = MaterialTheme.typography.bodyMedium.copy(color = TextSecondaryMuted)
            )

            Spacer(modifier = Modifier.height(Dimens.SpaceSmall))

            Row(
                horizontalArrangement = Arrangement.spacedBy(16.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = "Entry: ${activity.entryFeeDisplay}",
                    style = MaterialTheme.typography.bodySmall.copy(fontWeight = FontWeight.SemiBold)
                )
                if (activity.travelTimeToNextMinutes > 0) {
                    Text(
                        text = "Next: ~${activity.distanceToNextKm} km (${activity.travelTimeToNextMinutes}m)",
                        style = MaterialTheme.typography.bodySmall.copy(color = TextSecondaryMuted)
                    )
                }
            }
        }
    }
}

@Composable
fun MealBreakCard(meal: MealBreakOut) {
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
            Column {
                Text(
                    text = "${meal.mealType.replaceFirstChar { it.uppercase() }} (${meal.timeSlot})",
                    style = MaterialTheme.typography.labelMedium.copy(fontWeight = FontWeight.Bold)
                )
                Text(
                    text = meal.suggestion,
                    style = MaterialTheme.typography.bodySmall.copy(color = TextSecondaryMuted)
                )
            }
            Text(
                text = meal.estimatedCostDisplay,
                style = MaterialTheme.typography.labelMedium.copy(
                    fontWeight = FontWeight.Bold,
                    color = ForestGreenPrimary
                )
            )
        }
    }
}
