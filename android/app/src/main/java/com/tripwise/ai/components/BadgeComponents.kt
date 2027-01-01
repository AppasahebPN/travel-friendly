package com.tripwise.ai.components

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.Diamond
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.Schedule
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.tripwise.ai.theme.*

@Composable
fun HiddenGemBadge(modifier: Modifier = Modifier) {
    Box(
        modifier = modifier
            .background(GoldAccent.copy(alpha = 0.15f), RoundedCornerShape(Dimens.ChipCornerRadius))
            .padding(horizontal = 8.dp, vertical = 4.dp)
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Icon(
                imageVector = Icons.Default.Diamond,
                contentDescription = null,
                tint = GoldAccent,
                modifier = Modifier
                    .padding(end = 4.dp)
                    .size(14.dp)
            )
            Text(
                text = "Hidden Gem",
                style = MaterialTheme.typography.labelSmall.copy(
                    fontWeight = FontWeight.Bold,
                    color = Color(0xFF947600),
                    fontSize = 11.sp
                )
            )
        }
    }
}

@Composable
fun DurationBadge(days: Int, modifier: Modifier = Modifier) {
    Box(
        modifier = modifier
            .background(SageLight, RoundedCornerShape(Dimens.ChipCornerRadius))
            .padding(horizontal = 8.dp, vertical = 4.dp)
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Icon(
                imageVector = Icons.Default.Schedule,
                contentDescription = null,
                tint = ForestGreenPrimary,
                modifier = Modifier
                    .padding(end = 4.dp)
                    .size(14.dp)
            )
            Text(
                text = "$days Days",
                style = MaterialTheme.typography.labelSmall.copy(
                    fontWeight = FontWeight.SemiBold,
                    color = ForestGreenPrimary,
                    fontSize = 11.sp
                )
            )
        }
    }
}

@Composable
fun PriceBadge(displayAmount: String, modifier: Modifier = Modifier) {
    Box(
        modifier = modifier
            .background(ForestGreenPrimary, RoundedCornerShape(Dimens.ChipCornerRadius))
            .padding(horizontal = 10.dp, vertical = 5.dp)
    ) {
        Text(
            text = displayAmount,
            style = MaterialTheme.typography.labelLarge.copy(
                fontWeight = FontWeight.Bold,
                color = WarmSandSurface,
                fontSize = 12.sp
            )
        )
    }
}

@Composable
fun ConfidenceBadge(confidence: String, modifier: Modifier = Modifier) {
    val isVerified = confidence.contains("verif", ignoreCase = true)
    val bgColor = if (isVerified) SageLight else ChipBackground
    val textColor = if (isVerified) SuccessGreen else TextSecondaryMuted

    Box(
        modifier = modifier
            .background(bgColor, RoundedCornerShape(Dimens.ChipCornerRadius))
            .padding(horizontal = 8.dp, vertical = 3.dp)
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Icon(
                imageVector = if (isVerified) Icons.Default.CheckCircle else Icons.Default.Info,
                contentDescription = null,
                tint = textColor,
                modifier = Modifier
                    .padding(end = 4.dp)
                    .size(14.dp)
            )
            Text(
                text = confidence.replaceFirstChar { it.uppercase() },
                style = MaterialTheme.typography.labelSmall.copy(
                    color = textColor,
                    fontWeight = FontWeight.Medium,
                    fontSize = 10.sp
                )
            )
        }
    }
}
