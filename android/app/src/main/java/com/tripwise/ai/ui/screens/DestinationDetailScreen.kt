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
import com.tripwise.ai.data.model.Attraction
import com.tripwise.ai.data.model.DestinationDetail
import com.tripwise.ai.data.model.WeatherOut
import com.tripwise.ai.theme.*
import com.tripwise.ai.ui.viewmodels.DestinationDetailUiState
import com.tripwise.ai.ui.viewmodels.DestinationDetailViewModel

@Composable
fun DestinationDetailScreen(
    destinationId: Int,
    viewModel: DestinationDetailViewModel,
    onNavigateBack: () -> Unit,
    onPlanItineraryClick: (Int) -> Unit,
    onViewBudgetClick: (Int) -> Unit,
    onViewTransportClick: (Int) -> Unit,
    onViewAccommodationsClick: (Int) -> Unit,
    onViewMapClick: (Int) -> Unit,
    onAskAiClick: (Int) -> Unit
) {
    val uiState by viewModel.uiState.collectAsState()

    LaunchedEffect(destinationId) {
        viewModel.loadDestination(destinationId)
    }

    Scaffold(
        topBar = {
            TripWiseTopBar(
                title = "Destination Details",
                canNavigateBack = true,
                onNavigateBack = onNavigateBack
            )
        },
        containerColor = MaterialTheme.colorScheme.background
    ) { padding ->
        when (val state = uiState) {
            is DestinationDetailUiState.Loading -> LoadingView(modifier = Modifier.padding(padding))
            is DestinationDetailUiState.Error -> ErrorView(
                message = state.message,
                onRetry = { viewModel.loadDestination(destinationId) },
                modifier = Modifier.padding(padding)
            )
            is DestinationDetailUiState.Success -> {
                val dest = state.destination
                LazyColumn(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(padding)
                        .padding(horizontal = Dimens.SpaceMedium),
                    verticalArrangement = Arrangement.spacedBy(Dimens.SpaceLarge)
                ) {
                    // Header Card
                    item {
                        Spacer(modifier = Modifier.height(Dimens.SpaceSmall))
                        DetailHeaderCard(dest = dest, weather = state.weather)
                    }

                    // Quick Navigation Rows
                    item {
                        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.spacedBy(8.dp)
                            ) {
                                Button(
                                    onClick = { onPlanItineraryClick(dest.id) },
                                    modifier = Modifier.weight(1f),
                                    shape = RoundedCornerShape(Dimens.ButtonCornerRadius),
                                    colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.primary)
                                ) {
                                    Icon(Icons.Default.Route, contentDescription = null, modifier = Modifier.size(16.dp))
                                    Spacer(modifier = Modifier.width(4.dp))
                                    Text("Itinerary")
                                }
                                OutlinedButton(
                                    onClick = { onViewBudgetClick(dest.id) },
                                    modifier = Modifier.weight(1f),
                                    shape = RoundedCornerShape(Dimens.ButtonCornerRadius)
                                ) {
                                    Icon(Icons.Default.Payments, contentDescription = null, modifier = Modifier.size(16.dp))
                                    Spacer(modifier = Modifier.width(4.dp))
                                    Text("Budget")
                                }
                                OutlinedButton(
                                    onClick = { onViewTransportClick(dest.id) },
                                    modifier = Modifier.weight(1f),
                                    shape = RoundedCornerShape(Dimens.ButtonCornerRadius)
                                ) {
                                    Icon(Icons.Default.DirectionsBus, contentDescription = null, modifier = Modifier.size(16.dp))
                                    Spacer(modifier = Modifier.width(4.dp))
                                    Text("Transit")
                                }
                            }
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.spacedBy(8.dp)
                            ) {
                                OutlinedButton(
                                    onClick = { onViewMapClick(dest.id) },
                                    modifier = Modifier.weight(1f),
                                    shape = RoundedCornerShape(Dimens.ButtonCornerRadius)
                                ) {
                                    Icon(Icons.Default.Map, contentDescription = null, modifier = Modifier.size(16.dp))
                                    Spacer(modifier = Modifier.width(4.dp))
                                    Text("Map")
                                }
                                OutlinedButton(
                                    onClick = { onViewAccommodationsClick(dest.id) },
                                    modifier = Modifier.weight(1f),
                                    shape = RoundedCornerShape(Dimens.ButtonCornerRadius)
                                ) {
                                    Icon(Icons.Default.Hotel, contentDescription = null, modifier = Modifier.size(16.dp))
                                    Spacer(modifier = Modifier.width(4.dp))
                                    Text("Stays")
                                }
                                OutlinedButton(
                                    onClick = { onAskAiClick(dest.id) },
                                    modifier = Modifier.weight(1f),
                                    shape = RoundedCornerShape(Dimens.ButtonCornerRadius)
                                ) {
                                    Icon(Icons.Default.AutoAwesome, contentDescription = null, modifier = Modifier.size(16.dp))
                                    Spacer(modifier = Modifier.width(4.dp))
                                    Text("AI Help")
                                }
                            }
                        }
                    }

                    // Overview
                    item {
                        Card(
                            shape = RoundedCornerShape(Dimens.CardCornerRadius),
                            colors = CardDefaults.cardColors(containerColor = WarmSandSurface),
                            modifier = Modifier.fillMaxWidth()
                        ) {
                            Column(modifier = Modifier.padding(Dimens.SpaceMedium)) {
                                Text(
                                    text = "Overview",
                                    style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold)
                                )
                                Spacer(modifier = Modifier.height(Dimens.SpaceSmall))
                                Text(
                                    text = dest.description,
                                    style = MaterialTheme.typography.bodyLarge
                                )
                                if (dest.sourceUrl != null) {
                                    Spacer(modifier = Modifier.height(Dimens.SpaceSmall))
                                    Text(
                                        text = "Official Source: ${dest.sourceUrl}",
                                        style = MaterialTheme.typography.bodySmall.copy(color = TextSecondaryMuted)
                                    )
                                }
                            }
                        }
                    }

                    // Attractions List
                    item {
                        SectionHeader(
                            title = "Key Attractions & Entry Fees",
                            subtitle = "${dest.attractions.size} verified spots with timings and costs"
                        )
                    }

                    items(dest.attractions) { attr ->
                        AttractionDetailItem(attr = attr)
                    }

                    // Accommodations Preview
                    item {
                        SectionHeader(
                            title = "Budget Stays & Homestays",
                            subtitle = "Typical nightly rates per room or dorm bed",
                            actionText = "View All",
                            onActionClick = { onViewAccommodationsClick(dest.id) }
                        )
                    }

                    items(dest.accommodations.take(2)) { stay ->
                        StayDetailItem(stay = stay)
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
fun DetailHeaderCard(dest: DestinationDetail, weather: WeatherOut?) {
    Card(
        shape = RoundedCornerShape(Dimens.CardCornerRadius),
        colors = CardDefaults.cardColors(containerColor = WarmSandSurface),
        elevation = CardDefaults.cardElevation(defaultElevation = 3.dp),
        modifier = Modifier.fillMaxWidth()
    ) {
        Column(modifier = Modifier.padding(Dimens.SpaceMedium)) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.Top
            ) {
                Column {
                    Text(
                        text = dest.name,
                        style = MaterialTheme.typography.displayLarge.copy(
                            fontWeight = FontWeight.Bold,
                            fontSize = 26.sp,
                            color = ForestGreenPrimary
                        )
                    )
                    Text(
                        text = "${dest.state} • ${dest.region ?: "India"}",
                        style = MaterialTheme.typography.bodyMedium.copy(color = TextSecondaryMuted)
                    )
                }
                DurationBadge(days = dest.averageRecommendedDays)
            }

            Spacer(modifier = Modifier.height(Dimens.SpaceSmall))

            // Weather Pill if available
            if (weather != null) {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(SageLight, RoundedCornerShape(10.dp))
                        .padding(horizontal = 12.dp, vertical = 8.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Icon(
                        imageVector = Icons.Default.WbSunny,
                        contentDescription = null,
                        tint = ForestGreenPrimary,
                        modifier = Modifier.size(20.dp)
                    )
                    Spacer(modifier = Modifier.width(8.dp))
                    Text(
                        text = "${weather.temperatureCelsius}°C • ${weather.conditionDescription}",
                        style = MaterialTheme.typography.bodyMedium.copy(
                            fontWeight = FontWeight.SemiBold,
                            color = ForestGreenPrimary
                        )
                    )
                }
            }
        }
    }
}

@Composable
fun AttractionDetailItem(attr: Attraction) {
    Card(
        shape = RoundedCornerShape(12.dp),
        colors = CardDefaults.cardColors(containerColor = WarmSandSurface),
        modifier = Modifier.fillMaxWidth()
    ) {
        Column(modifier = Modifier.padding(Dimens.SpaceMedium)) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = attr.name,
                    style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold)
                )
                val feeDisplay = if (attr.fees.isEmpty() || attr.fees[0].amountPaise == 0L) {
                    "Free Entry"
                } else {
                    "₹${attr.fees[0].amountPaise / 100}"
                }
                PriceBadge(displayAmount = feeDisplay)
            }
            Spacer(modifier = Modifier.height(4.dp))
            Text(
                text = attr.description,
                style = MaterialTheme.typography.bodyMedium.copy(color = TextSecondaryMuted)
            )
            Spacer(modifier = Modifier.height(6.dp))
            Row(
                horizontalArrangement = Arrangement.spacedBy(12.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = "⏱ ~${attr.typicalVisitDurationMinutes} mins",
                    style = MaterialTheme.typography.bodySmall.copy(color = TextSecondaryMuted)
                )
                if (attr.permitRequired) {
                    Text(
                        text = "⚠️ Permit Required",
                        style = MaterialTheme.typography.bodySmall.copy(color = WarningAmber)
                    )
                }
            }
        }
    }
}

@Composable
fun StayDetailItem(stay: com.tripwise.ai.data.model.Accommodation) {
    Card(
        shape = RoundedCornerShape(12.dp),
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
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = stay.name,
                    style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold)
                )
                Text(
                    text = "${stay.accommodationType.replaceFirstChar { it.uppercase() }} • Max ${stay.maxGuests} guests",
                    style = MaterialTheme.typography.bodySmall.copy(color = TextSecondaryMuted)
                )
            }
            val price = stay.indicativePricePaise?.let { "₹${it / 100} / night" } ?: "Rates on request"
            PriceBadge(displayAmount = price)
        }
    }
}
