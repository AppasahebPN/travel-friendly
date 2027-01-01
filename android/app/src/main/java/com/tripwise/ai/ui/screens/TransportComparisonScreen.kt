package com.tripwise.ai.ui.screens

import android.content.Intent
import android.net.Uri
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
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.tripwise.ai.components.*
import com.tripwise.ai.data.model.TransportOption
import com.tripwise.ai.theme.*
import com.tripwise.ai.ui.viewmodels.TransportUiState
import com.tripwise.ai.ui.viewmodels.TransportViewModel

@Composable
fun TransportComparisonScreen(
    destinationId: Int,
    originCity: String = "New Delhi",
    viewModel: TransportViewModel,
    onNavigateBack: () -> Unit
) {
    val uiState by viewModel.uiState.collectAsState()
    val context = LocalContext.current

    LaunchedEffect(destinationId, originCity) {
        viewModel.loadTransportOptions(destinationId, originCity)
    }

    Scaffold(
        topBar = {
            TripWiseTopBar(
                title = "Transit Options",
                canNavigateBack = true,
                onNavigateBack = onNavigateBack
            )
        },
        containerColor = MaterialTheme.colorScheme.background
    ) { padding ->
        when (val state = uiState) {
            is TransportUiState.Loading -> LoadingView(
                message = "Comparing trains, buses, and local rental options...",
                modifier = Modifier.padding(padding)
            )
            is TransportUiState.Error -> ErrorView(
                message = state.message,
                onRetry = { viewModel.loadTransportOptions(destinationId, originCity) },
                modifier = Modifier.padding(padding)
            )
            is TransportUiState.Success -> {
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
                            text = "From $originCity to Destination",
                            style = MaterialTheme.typography.titleMedium.copy(
                                fontWeight = FontWeight.Bold,
                                color = ForestGreenPrimary
                            )
                        )
                        Text(
                            text = "Cheapest practical options compared. Click to visit official partner portals.",
                            style = MaterialTheme.typography.bodySmall.copy(color = TextSecondaryMuted)
                        )
                    }

                    // Transport items
                    items(state.options) { option ->
                        TransportOptionCard(
                            option = option,
                            onBookClick = {
                                val url = option.sourceUrl ?: "https://www.irctc.co.in"
                                viewModel.onBookingClicked(option.transportType, url)
                                val intent = Intent(Intent.ACTION_VIEW, Uri.parse(url))
                                context.startActivity(intent)
                            }
                        )
                    }

                    // Scooter Fuel Estimator Card
                    item {
                        SectionHeader(
                            title = "Local Scooter / Bike Fuel Estimator",
                            subtitle = "Calculated using current fuel price ₹${state.estimatedFuelPerLiter}/L & ~${state.scooterMileageKmPerLiter} km/L"
                        )
                        Card(
                            shape = RoundedCornerShape(12.dp),
                            colors = CardDefaults.cardColors(containerColor = WarmSandSurface),
                            modifier = Modifier.fillMaxWidth()
                        ) {
                            Column(modifier = Modifier.padding(Dimens.SpaceMedium)) {
                                Text(
                                    text = "Self-Drive Rental: ₹500/day + Fuel",
                                    style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold)
                                )
                                Spacer(modifier = Modifier.height(4.dp))
                                Text(
                                    text = "Estimated running cost: ₹2.50 per kilometer. For a 100km total trip, fuel cost is approximately ₹250. Split between two riders, this equals ~₹125/person.",
                                    style = MaterialTheme.typography.bodyMedium.copy(color = TextSecondaryMuted)
                                )
                            }
                        }
                    }

                    // Affiliate Disclosure
                    item {
                        Box(
                            modifier = Modifier
                                .fillMaxWidth()
                                .background(ChipBackground, RoundedCornerShape(10.dp))
                                .padding(Dimens.SpaceMedium)
                        ) {
                            Text(
                                text = "Transparency Notice: TripWise AI redirects to official IRCTC, RedBus, or airline portals for live seat availability and final checkout. No bookings are processed in-app.",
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
fun TransportOptionCard(
    option: TransportOption,
    onBookClick: () -> Unit
) {
    val icon = when (option.transportType.lowercase()) {
        "train" -> Icons.Default.Train
        "flight" -> Icons.Default.Flight
        "bus" -> Icons.Default.DirectionsBus
        else -> Icons.Default.DirectionsCar
    }

    Card(
        shape = RoundedCornerShape(Dimens.CardCornerRadius),
        colors = CardDefaults.cardColors(containerColor = WarmSandSurface),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp),
        modifier = Modifier.fillMaxWidth()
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
                            .background(SageLight, RoundedCornerShape(10.dp)),
                        contentAlignment = Alignment.Center
                    ) {
                        Icon(imageVector = icon, contentDescription = null, tint = ForestGreenPrimary)
                    }
                    Spacer(modifier = Modifier.width(Dimens.SpaceMedium))
                    Column {
                        Text(
                            text = option.transportType.replaceFirstChar { it.uppercase() },
                            style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold)
                        )
                        val dur = option.estimatedDurationMinutes?.let { "${it / 60}h ${it % 60}m" } ?: "Approx duration"
                        Text(
                            text = dur,
                            style = MaterialTheme.typography.bodySmall.copy(color = TextSecondaryMuted)
                        )
                    }
                }
                PriceBadge(displayAmount = option.priceDisplay)
            }

            Spacer(modifier = Modifier.height(Dimens.SpaceMedium))

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                ConfidenceBadge(confidence = option.verificationStatus)
                Button(
                    onClick = onBookClick,
                    shape = RoundedCornerShape(Dimens.ButtonCornerRadius),
                    colors = ButtonDefaults.buttonColors(containerColor = ForestGreenPrimary)
                ) {
                    Text("Check Seats")
                    Spacer(modifier = Modifier.width(4.dp))
                    Icon(
                        imageVector = Icons.Default.OpenInNew,
                        contentDescription = null,
                        modifier = Modifier.size(14.dp)
                    )
                }
            }
        }
    }
}
