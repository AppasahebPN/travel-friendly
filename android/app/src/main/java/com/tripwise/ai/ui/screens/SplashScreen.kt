package com.tripwise.ai.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.CompassCalibration
import androidx.compose.material.icons.filled.Explore
import androidx.compose.material.icons.filled.Savings
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.tripwise.ai.theme.*
import kotlinx.coroutines.delay

@Composable
fun SplashScreen(
    onSplashFinished: () -> Unit
) {
    LaunchedEffect(Unit) {
        delay(1200)
        onSplashFinished()
    }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(ForestGreenPrimary),
        contentAlignment = Alignment.Center
    ) {
        Column(
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(Dimens.SpaceMedium)
        ) {
            Icon(
                imageVector = Icons.Default.Explore,
                contentDescription = "TripWise AI Logo",
                tint = GoldAccent,
                modifier = Modifier.size(72.dp)
            )
            Text(
                text = "TripWise AI",
                style = MaterialTheme.typography.displayLarge.copy(
                    color = WarmSandSurface,
                    fontWeight = FontWeight.Bold,
                    fontSize = 34.sp
                )
            )
            Text(
                text = "Explore More. Spend Less.",
                style = MaterialTheme.typography.titleMedium.copy(
                    color = SageLight,
                    fontWeight = FontWeight.Medium
                )
            )
        }
    }
}

@Composable
fun OnboardingScreen(
    onContinue: () -> Unit,
    onGuestBrowse: () -> Unit
) {
    Scaffold(
        containerColor = MaterialTheme.colorScheme.background
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(Dimens.SpaceLarge),
            verticalArrangement = Arrangement.SpaceBetween,
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Column(
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.spacedBy(Dimens.SpaceSmall)
            ) {
                Spacer(modifier = Modifier.height(32.dp))
                Icon(
                    imageVector = Icons.Default.CompassCalibration,
                    contentDescription = null,
                    tint = ForestGreenPrimary,
                    modifier = Modifier.size(64.dp)
                )
                Text(
                    text = "Welcome to TripWise AI",
                    style = MaterialTheme.typography.displayLarge.copy(
                        fontSize = 28.sp,
                        fontWeight = FontWeight.Bold,
                        color = ForestGreenPrimary
                    ),
                    textAlign = TextAlign.Center
                )
                Text(
                    text = "India's smartest budget travel companion. Plan authentic, affordable journeys with verified itineraries and transparent pricing.",
                    style = MaterialTheme.typography.bodyLarge.copy(color = TextSecondaryMuted),
                    textAlign = TextAlign.Center,
                    modifier = Modifier.padding(top = 8.dp)
                )
            }

            Column(
                verticalArrangement = Arrangement.spacedBy(Dimens.SpaceMedium),
                modifier = Modifier.fillMaxWidth()
            ) {
                OnboardingFeatureItem(
                    icon = Icons.Default.Savings,
                    title = "Deterministic Budget Engine",
                    desc = "Real costs for trains, buses, homestays, and state entry fees. No hidden math."
                )
                OnboardingFeatureItem(
                    icon = Icons.Default.Explore,
                    title = "Geographic Route Optimizer",
                    desc = "Sequenced day-by-day plans clustering nearby spots to save transit time & money."
                )
            }

            Column(
                verticalArrangement = Arrangement.spacedBy(Dimens.SpaceSmall),
                modifier = Modifier.fillMaxWidth()
            ) {
                Button(
                    onClick = onContinue,
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(52.dp),
                    shape = RoundedCornerShape(Dimens.ButtonCornerRadius),
                    colors = ButtonDefaults.buttonColors(containerColor = ForestGreenPrimary)
                ) {
                    Text(
                        text = "Get Started",
                        style = MaterialTheme.typography.titleMedium.copy(color = WarmSandSurface)
                    )
                }

                TextButton(
                    onClick = onGuestBrowse,
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Text(
                        text = "Explore as Guest",
                        style = MaterialTheme.typography.bodyLarge.copy(
                            color = ForestGreenPrimary,
                            fontWeight = FontWeight.SemiBold
                        )
                    )
                }
            }
        }
    }
}

@Composable
private fun OnboardingFeatureItem(
    icon: ImageVector,
    title: String,
    desc: String
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .background(WarmSandSurface, RoundedCornerShape(Dimens.CardCornerRadius))
            .padding(Dimens.SpaceMedium),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Box(
            modifier = Modifier
                .size(44.dp)
                .background(SageLight, RoundedCornerShape(12.dp)),
            contentAlignment = Alignment.Center
        ) {
            Icon(imageVector = icon, contentDescription = null, tint = ForestGreenPrimary)
        }
        Spacer(modifier = Modifier.width(Dimens.SpaceMedium))
        Column {
            Text(
                text = title,
                style = MaterialTheme.typography.titleMedium.copy(
                    fontWeight = FontWeight.Bold,
                    color = TextPrimaryDark
                )
            )
            Text(
                text = desc,
                style = MaterialTheme.typography.bodyMedium.copy(color = TextSecondaryMuted)
            )
        }
    }
}
