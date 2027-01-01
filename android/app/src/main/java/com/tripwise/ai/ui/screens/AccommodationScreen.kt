package com.tripwise.ai.ui.screens

import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Hotel
import androidx.compose.material.icons.filled.OpenInNew
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.tripwise.ai.components.*
import com.tripwise.ai.data.model.Accommodation
import com.tripwise.ai.theme.*
import com.tripwise.ai.ui.viewmodels.DestinationDetailUiState
import com.tripwise.ai.ui.viewmodels.DestinationDetailViewModel

@Composable
fun AccommodationScreen(
    destinationId: Int,
    viewModel: DestinationDetailViewModel,
    onNavigateBack: () -> Unit
) {
    val uiState by viewModel.uiState.collectAsState()
    val context = LocalContext.current

    LaunchedEffect(destinationId) {
        viewModel.loadDestination(destinationId)
    }

    Scaffold(
        topBar = {
            TripWiseTopBar(
                title = "Stays & Homestays",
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
                val accommodations = state.destination.accommodations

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
                            text = "Verified Budget Accommodations in ${state.destination.name}",
                            style = MaterialTheme.typography.titleMedium.copy(
                                fontWeight = FontWeight.Bold,
                                color = ForestGreenPrimary
                            )
                        )
                        Text(
                            text = "Filtered for clean, budget-friendly homestays, hostels & guesthouses.",
                            style = MaterialTheme.typography.bodySmall.copy(color = TextSecondaryMuted)
                        )
                    }

                    items(accommodations) { stay ->
                        AccommodationCard(
                            stay = stay,
                            onBookClick = {
                                val url = stay.effectiveBookingUrl
                                val intent = Intent(Intent.ACTION_VIEW, Uri.parse(url))
                                context.startActivity(intent)
                            }
                        )
                    }

                    item {
                        Box(
                            modifier = Modifier
                                .fillMaxWidth()
                                .background(ChipBackground, RoundedCornerShape(10.dp))
                                .padding(Dimens.SpaceMedium)
                        ) {
                            Text(
                                text = "Note: Room rates vary across holiday weekends and high season. Booking is completed on verified partner platforms.",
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
fun AccommodationCard(
    stay: Accommodation,
    onBookClick: () -> Unit
) {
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
                        Icon(imageVector = Icons.Default.Hotel, contentDescription = null, tint = ForestGreenPrimary)
                    }
                    Spacer(modifier = Modifier.width(Dimens.SpaceMedium))
                    Column {
                        Text(
                            text = stay.name,
                            style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold)
                        )
                        Text(
                            text = "${stay.accommodationType.replaceFirstChar { it.uppercase() }} • Max ${stay.maxGuests} guests",
                            style = MaterialTheme.typography.bodySmall.copy(color = TextSecondaryMuted)
                        )
                    }
                }
                val price = stay.indicativePricePaise?.let { "₹${it / 100}" } ?: "₹800"
                PriceBadge(displayAmount = "$price / night")
            }

            Spacer(modifier = Modifier.height(Dimens.SpaceMedium))

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                ConfidenceBadge(confidence = stay.verificationStatus)
                Button(
                    onClick = onBookClick,
                    shape = RoundedCornerShape(Dimens.ButtonCornerRadius),
                    colors = ButtonDefaults.buttonColors(containerColor = ForestGreenPrimary)
                ) {
                    Text("Check Availability")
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
