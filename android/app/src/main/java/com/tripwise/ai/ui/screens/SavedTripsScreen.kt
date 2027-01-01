package com.tripwise.ai.ui.screens

import android.content.Intent
import androidx.compose.foundation.clickable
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
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.tripwise.ai.components.*
import com.tripwise.ai.data.local.SavedTripEntity
import com.tripwise.ai.theme.*
import com.tripwise.ai.ui.viewmodels.SavedTripsViewModel

@Composable
fun SavedTripsScreen(
    viewModel: SavedTripsViewModel,
    onNavigateBack: () -> Unit,
    onPlanTripClick: () -> Unit,
    onTripClick: (Int) -> Unit,
    onExpensesClick: (Int, Long) -> Unit,
    onMapClick: (Int) -> Unit
) {
    val savedTrips by viewModel.savedTrips.collectAsStateWithLifecycle()
    val context = LocalContext.current

    Scaffold(
        topBar = {
            TripWiseTopBar(
                title = "My Saved Trips",
                canNavigateBack = true,
                onNavigateBack = onNavigateBack
            )
        },
        containerColor = MaterialTheme.colorScheme.background
    ) { padding ->
        if (savedTrips.isEmpty()) {
            EmptyStateView(
                title = "No Saved Trips Yet",
                description = "Trips you plan and save will be stored right here on your device for offline reading.",
                actionLabel = "Plan a Trip",
                onAction = onPlanTripClick,
                modifier = Modifier.padding(padding)
            )
        } else {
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
                        text = "Available Offline (${savedTrips.size})",
                        style = MaterialTheme.typography.titleMedium.copy(
                            fontWeight = FontWeight.Bold,
                            color = MaterialTheme.colorScheme.primary
                        )
                    )
                }

                items(savedTrips, key = { it.id }) { trip ->
                    SavedTripCard(
                        trip = trip,
                        onClick = { onTripClick(trip.destinationId) },
                        onExpensesClick = { onExpensesClick(trip.destinationId, trip.id) },
                        onMapClick = { onMapClick(trip.destinationId) },
                        onShare = {
                            val sendIntent = Intent().apply {
                                action = Intent.ACTION_SEND
                                putExtra(
                                    Intent.EXTRA_TEXT,
                                    "Check out my planned trip to ${trip.destinationName} on TripWise AI! Budget: ${formatInrFromPaise(trip.budgetAmountPaise)} (${trip.durationDays} days)."
                                )
                                type = "text/plain"
                            }
                            context.startActivity(Intent.createChooser(sendIntent, "Share Trip Itinerary"))
                        },
                        onDelete = { viewModel.deleteTrip(trip.id) }
                    )
                }

                item { Spacer(modifier = Modifier.height(Dimens.SpaceLarge)) }
            }
        }
    }
}

@Composable
fun SavedTripCard(
    trip: SavedTripEntity,
    onClick: () -> Unit,
    onExpensesClick: () -> Unit,
    onMapClick: () -> Unit,
    onShare: () -> Unit,
    onDelete: () -> Unit
) {
    Card(
        shape = RoundedCornerShape(Dimens.CardCornerRadius),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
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
                Column(modifier = Modifier.weight(1f)) {
                    Text(
                        text = trip.title,
                        style = MaterialTheme.typography.titleMedium.copy(
                            fontWeight = FontWeight.Bold,
                            color = MaterialTheme.colorScheme.primary
                        )
                    )
                    Text(
                        text = "From ${trip.originName} • ${trip.destinationName}",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
                PriceBadge(displayAmount = formatInrFromPaise(trip.budgetAmountPaise))
            }

            Spacer(modifier = Modifier.height(Dimens.SpaceSmall))

            Row(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
                DurationBadge(days = trip.durationDays)
                ConfidenceBadge(confidence = if (trip.syncStatus == "synced") "Synced" else "Offline Cached")
            }

            Spacer(modifier = Modifier.height(Dimens.SpaceSmall))

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                    TextButton(onClick = onExpensesClick) { Text("Expenses") }
                    TextButton(onClick = onMapClick) { Text("Map") }
                }
                Row {
                    IconButton(onClick = onShare) {
                        Icon(Icons.Default.Share, contentDescription = "Share", tint = MaterialTheme.colorScheme.primary)
                    }
                    IconButton(onClick = onDelete) {
                        Icon(Icons.Default.DeleteOutline, contentDescription = "Delete", tint = ErrorRed)
                    }
                }
            }
        }
    }
}
