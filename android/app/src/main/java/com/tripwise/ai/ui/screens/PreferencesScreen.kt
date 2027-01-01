package com.tripwise.ai.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Remove
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.tripwise.ai.components.TripWiseTopBar
import com.tripwise.ai.data.model.TripPreferencesRequest
import com.tripwise.ai.theme.*
import com.tripwise.ai.ui.viewmodels.PreferencesViewModel

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun PreferencesScreen(
    viewModel: PreferencesViewModel,
    onNavigateBack: () -> Unit,
    onPreferencesSubmitted: (TripPreferencesRequest) -> Unit
) {
    val formState by viewModel.formState.collectAsState()
    val scrollState = rememberScrollState()

    val availableInterests = listOf(
        "nature", "trekking", "waterfall", "historical",
        "heritage", "beach", "cultural", "adventure", "food"
    )

    Scaffold(
        topBar = {
            TripWiseTopBar(
                title = "Trip Preferences",
                canNavigateBack = true,
                onNavigateBack = onNavigateBack
            )
        },
        containerColor = MaterialTheme.colorScheme.background
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .verticalScroll(scrollState)
                .padding(Dimens.SpaceMedium),
            verticalArrangement = Arrangement.spacedBy(Dimens.SpaceLarge)
        ) {
            // Origin City
            Card(
                shape = RoundedCornerShape(Dimens.CardCornerRadius),
                colors = CardDefaults.cardColors(containerColor = WarmSandSurface),
                modifier = Modifier.fillMaxWidth()
            ) {
                Column(modifier = Modifier.padding(Dimens.SpaceMedium)) {
                    Text(
                        text = "Starting City",
                        style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold)
                    )
                    Spacer(modifier = Modifier.height(Dimens.SpaceSmall))
                    OutlinedTextField(
                        value = formState.originCity,
                        onValueChange = { viewModel.updateOrigin(it) },
                        placeholder = { Text("e.g. New Delhi, Bengaluru, Mumbai") },
                        modifier = Modifier.fillMaxWidth(),
                        singleLine = true
                    )
                }
            }

            // Budget & Basis
            Card(
                shape = RoundedCornerShape(Dimens.CardCornerRadius),
                colors = CardDefaults.cardColors(containerColor = WarmSandSurface),
                modifier = Modifier.fillMaxWidth()
            ) {
                Column(modifier = Modifier.padding(Dimens.SpaceMedium)) {
                    Text(
                        text = "Budget",
                        style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold)
                    )
                    Spacer(modifier = Modifier.height(Dimens.SpaceSmall))
                    OutlinedTextField(
                        value = formState.budgetAmountStr,
                        onValueChange = { viewModel.updateBudget(it) },
                        label = { Text("Amount (₹ INR)") },
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                        modifier = Modifier.fillMaxWidth(),
                        singleLine = true
                    )

                    Spacer(modifier = Modifier.height(Dimens.SpaceSmall))
                    Text(
                        text = "Budget Basis:",
                        style = MaterialTheme.typography.bodySmall.copy(fontWeight = FontWeight.SemiBold)
                    )
                    Spacer(modifier = Modifier.height(4.dp))
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(Dimens.SpaceSmall)
                    ) {
                        FilterChip(
                            selected = formState.budgetBasis == "per_person",
                            onClick = { viewModel.updateBudgetBasis("per_person") },
                            label = { Text("Per Person") },
                            colors = FilterChipDefaults.filterChipColors(
                                selectedContainerColor = ForestGreenPrimary,
                                selectedLabelColor = WarmSandSurface
                            )
                        )
                        FilterChip(
                            selected = formState.budgetBasis == "total_group",
                            onClick = { viewModel.updateBudgetBasis("total_group") },
                            label = { Text("Total Group Budget") },
                            colors = FilterChipDefaults.filterChipColors(
                                selectedContainerColor = ForestGreenPrimary,
                                selectedLabelColor = WarmSandSurface
                            )
                        )
                    }
                }
            }

            // Travelers & Duration Counters
            Card(
                shape = RoundedCornerShape(Dimens.CardCornerRadius),
                colors = CardDefaults.cardColors(containerColor = WarmSandSurface),
                modifier = Modifier.fillMaxWidth()
            ) {
                Column(
                    modifier = Modifier.padding(Dimens.SpaceMedium),
                    verticalArrangement = Arrangement.spacedBy(Dimens.SpaceMedium)
                ) {
                    // Travelers
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Column {
                            Text(
                                text = "Travelers",
                                style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold)
                            )
                            Text(
                                text = "Shares rooms & vehicle expenses",
                                style = MaterialTheme.typography.bodySmall.copy(color = TextSecondaryMuted)
                            )
                        }
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            IconButton(onClick = { viewModel.updateTravelerCount(formState.travelerCount - 1) }) {
                                Icon(Icons.Default.Remove, contentDescription = "Decrease")
                            }
                            Text(
                                text = "${formState.travelerCount}",
                                style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold),
                                modifier = Modifier.padding(horizontal = 12.dp)
                            )
                            IconButton(onClick = { viewModel.updateTravelerCount(formState.travelerCount + 1) }) {
                                Icon(Icons.Default.Add, contentDescription = "Increase")
                            }
                        }
                    }

                    HorizontalDivider(color = BorderSubtle)

                    // Duration
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Column {
                            Text(
                                text = "Trip Duration",
                                style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold)
                            )
                            Text(
                                text = "Number of days available",
                                style = MaterialTheme.typography.bodySmall.copy(color = TextSecondaryMuted)
                            )
                        }
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            IconButton(onClick = { viewModel.updateDuration(formState.durationDays - 1) }) {
                                Icon(Icons.Default.Remove, contentDescription = "Decrease")
                            }
                            Text(
                                text = "${formState.durationDays} Days",
                                style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold),
                                modifier = Modifier.padding(horizontal = 8.dp)
                            )
                            IconButton(onClick = { viewModel.updateDuration(formState.durationDays + 1) }) {
                                Icon(Icons.Default.Add, contentDescription = "Increase")
                            }
                        }
                    }
                }
            }

            // Travel Pace & Crowd Preference
            Card(
                shape = RoundedCornerShape(Dimens.CardCornerRadius),
                colors = CardDefaults.cardColors(containerColor = WarmSandSurface),
                modifier = Modifier.fillMaxWidth()
            ) {
                Column(
                    modifier = Modifier.padding(Dimens.SpaceMedium),
                    verticalArrangement = Arrangement.spacedBy(Dimens.SpaceSmall)
                ) {
                    Text(
                        text = "Preferred Travel Pace",
                        style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold)
                    )
                    Row(horizontalArrangement = Arrangement.spacedBy(Dimens.SpaceSmall)) {
                        listOf("relaxed" to "Relaxed (2/day)", "moderate" to "Moderate (3/day)", "fast" to "Fast (4+/day)").forEach { (key, label) ->
                            FilterChip(
                                selected = formState.pace == key,
                                onClick = { viewModel.updatePace(key) },
                                label = { Text(label) },
                                colors = FilterChipDefaults.filterChipColors(
                                    selectedContainerColor = SageLight,
                                    selectedLabelColor = ForestGreenPrimary
                                )
                            )
                        }
                    }
                }
            }

            // Interests Tag Selector
            Card(
                shape = RoundedCornerShape(Dimens.CardCornerRadius),
                colors = CardDefaults.cardColors(containerColor = WarmSandSurface),
                modifier = Modifier.fillMaxWidth()
            ) {
                Column(modifier = Modifier.padding(Dimens.SpaceMedium)) {
                    Text(
                        text = "Travel Interests",
                        style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold)
                    )
                    Spacer(modifier = Modifier.height(Dimens.SpaceSmall))
                    FlowRow(
                        horizontalArrangement = Arrangement.spacedBy(Dimens.SpaceSmall),
                        verticalArrangement = Arrangement.spacedBy(Dimens.SpaceSmall)
                    ) {
                        availableInterests.forEach { tag ->
                            val isSelected = formState.selectedInterests.contains(tag)
                            FilterChip(
                                selected = isSelected,
                                onClick = { viewModel.toggleInterest(tag) },
                                label = { Text(tag.replaceFirstChar { it.uppercase() }) },
                                colors = FilterChipDefaults.filterChipColors(
                                    selectedContainerColor = ForestGreenPrimary,
                                    selectedLabelColor = WarmSandSurface
                                )
                            )
                        }
                    }
                }
            }

            // Error banner if validation failed
            if (formState.errorMessage != null) {
                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(ErrorRed.copy(alpha = 0.1f), RoundedCornerShape(8.dp))
                        .padding(Dimens.SpaceMedium)
                ) {
                    Text(
                        text = formState.errorMessage!!,
                        style = MaterialTheme.typography.bodyMedium.copy(color = ErrorRed)
                    )
                }
            }

            // Submit Button
            Button(
                onClick = {
                    val req = viewModel.validateAndBuildRequest()
                    if (req != null) {
                        onPreferencesSubmitted(req)
                    }
                },
                modifier = Modifier
                    .fillMaxWidth()
                    .height(54.dp),
                shape = RoundedCornerShape(Dimens.ButtonCornerRadius),
                colors = ButtonDefaults.buttonColors(containerColor = ForestGreenPrimary)
            ) {
                Icon(Icons.Default.Search, contentDescription = null, tint = WarmSandSurface)
                Spacer(modifier = Modifier.width(Dimens.SpaceSmall))
                Text(
                    text = "Discover Destinations",
                    style = MaterialTheme.typography.titleMedium.copy(
                        color = WarmSandSurface,
                        fontWeight = FontWeight.Bold
                    )
                )
            }
            Spacer(modifier = Modifier.height(Dimens.SpaceLarge))
        }
    }
}
