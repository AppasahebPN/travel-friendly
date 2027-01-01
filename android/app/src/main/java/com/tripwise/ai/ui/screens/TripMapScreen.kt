package com.tripwise.ai.ui.screens

import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectTapGestures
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
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.tripwise.ai.components.*
import com.tripwise.ai.data.model.MapMarkerDto
import com.tripwise.ai.theme.*
import com.tripwise.ai.ui.viewmodels.TripMapUiState
import com.tripwise.ai.ui.viewmodels.TripMapViewModel
import kotlin.math.hypot

@Composable
fun TripMapScreen(
    destinationId: Int,
    viewModel: TripMapViewModel,
    onNavigateBack: () -> Unit,
    onOpenDetail: (Int) -> Unit
) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()
    val context = LocalContext.current

    LaunchedEffect(destinationId) {
        viewModel.loadMap(destinationId)
    }

    Scaffold(
        topBar = {
            TripWiseTopBar(
                title = "Interactive Trip Map",
                canNavigateBack = true,
                onNavigateBack = onNavigateBack,
                actions = {
                    if (uiState is TripMapUiState.Success) {
                        val url = (uiState as TripMapUiState.Success).mapPayload.osmUrl
                        IconButton(onClick = {
                            context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)))
                        }) {
                            Icon(Icons.Default.OpenInNew, contentDescription = "Open in OpenStreetMap", tint = WarmSandSurface)
                        }
                    }
                }
            )
        },
        containerColor = MaterialTheme.colorScheme.background
    ) { padding ->
        when (val state = uiState) {
            is TripMapUiState.Loading -> LoadingView(
                message = "Loading map markers & itinerary route...",
                modifier = Modifier.padding(padding)
            )
            is TripMapUiState.Error -> ErrorView(
                message = state.message,
                onRetry = { viewModel.loadMap(destinationId) },
                modifier = Modifier.padding(padding)
            )
            is TripMapUiState.Success -> {
                val markers = state.allMarkers
                val lats = markers.map { it.latitude }
                val lons = markers.map { it.longitude }
                val minLat = (lats.minOrNull() ?: 0.0) - 0.02
                val maxLat = (lats.maxOrNull() ?: 1.0) + 0.02
                val minLon = (lons.minOrNull() ?: 0.0) - 0.02
                val maxLon = (lons.maxOrNull() ?: 1.0) + 0.02

                val mapBg = MaterialTheme.colorScheme.surfaceVariant
                val gridColor = MaterialTheme.colorScheme.outline.copy(alpha = 0.4f)
                val destColor = MaterialTheme.colorScheme.primary
                val routeColor = SageAccent
                val stayColor = InfoBlue
                val selectedColor = TerracottaAccent

                Column(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(padding)
                        .padding(horizontal = Dimens.SpaceMedium),
                    verticalArrangement = Arrangement.spacedBy(Dimens.SpaceSmall)
                ) {
                    Spacer(modifier = Modifier.height(4.dp))

                    // Interactive Coordinate Canvas with Route Line + Pins
                    Box(
                        modifier = Modifier
                            .fillMaxWidth()
                            .height(260.dp)
                            .background(mapBg, RoundedCornerShape(16.dp))
                    ) {
                        Canvas(
                            modifier = Modifier
                                .fillMaxSize()
                                .padding(20.dp)
                                .pointerInput(markers) {
                                    detectTapGestures { tap ->
                                        val w = size.width.toFloat()
                                        val h = size.height.toFloat()
                                        val hit = markers.minByOrNull { m ->
                                            val x = ((m.longitude - minLon) / (maxLon - minLon)).toFloat() * w
                                            val y = ((maxLat - m.latitude) / (maxLat - minLat)).toFloat() * h
                                            hypot(tap.x - x, tap.y - y)
                                        }
                                        if (hit != null) viewModel.selectMarker(hit)
                                    }
                                }
                        ) {
                            val w = size.width
                            val h = size.height
                            for (i in 0..4) {
                                drawLine(gridColor, Offset(0f, h * i / 4f), Offset(w, h * i / 4f), 1f)
                                drawLine(gridColor, Offset(w * i / 4f, 0f), Offset(w * i / 4f, h), 1f)
                            }

                            fun project(m: MapMarkerDto): Offset {
                                val x = ((m.longitude - minLon) / (maxLon - minLon)).toFloat().coerceIn(0f, 1f) * w
                                val y = ((maxLat - m.latitude) / (maxLat - minLat)).toFloat().coerceIn(0f, 1f) * h
                                return Offset(x, y)
                            }

                            // Itinerary polyline connecting attraction stops
                            val stops = markers.filter { it.type != "accommodation" && it.type != "destination" }
                            for (i in 0 until stops.size - 1) {
                                drawLine(
                                    color = routeColor,
                                    start = project(stops[i]),
                                    end = project(stops[i + 1]),
                                    strokeWidth = 5f,
                                    pathEffect = PathEffect.dashPathEffect(floatArrayOf(12f, 8f))
                                )
                            }

                            markers.forEach { m ->
                                val isSel = state.selectedMarker?.id == m.id && state.selectedMarker.type == m.type
                                val c = when {
                                    isSel -> selectedColor
                                    m.type == "destination" -> destColor
                                    m.type == "accommodation" -> stayColor
                                    else -> GoldAccent
                                }
                                drawCircle(color = c, radius = if (isSel) 20f else 13f, center = project(m))
                            }
                        }

                        Text(
                            text = "${state.mapPayload.destinationName} • ${state.mapPayload.attribution}",
                            style = MaterialTheme.typography.labelSmall.copy(fontSize = 10.sp),
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier = Modifier
                                .align(Alignment.BottomStart)
                                .padding(10.dp)
                        )
                    }

                    // Legend
                    Row(horizontalArrangement = Arrangement.spacedBy(12.dp), verticalAlignment = Alignment.CenterVertically) {
                        LegendDot(destColor, "Center")
                        LegendDot(GoldAccent, "Attraction")
                        LegendDot(stayColor, "Stay")
                        LegendDot(routeColor, "Route")
                    }

                    // Selected marker detail card
                    state.selectedMarker?.let { m ->
                        Card(
                            shape = RoundedCornerShape(12.dp),
                            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
                            modifier = Modifier.fillMaxWidth()
                        ) {
                            Column(modifier = Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                                Text(m.name, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
                                Text(
                                    text = "${m.type.replaceFirstChar { it.uppercase() }} • ${String.format("%.1f", m.distanceFromCenterKm)} km from center",
                                    style = MaterialTheme.typography.bodySmall,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                    Button(onClick = {
                                        val url = m.directionsUrl ?: m.osmUrl
                                        if (url.isNotBlank()) {
                                            context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)))
                                        }
                                    }) {
                                        Icon(Icons.Default.Directions, contentDescription = null, modifier = Modifier.size(16.dp))
                                        Spacer(modifier = Modifier.width(4.dp))
                                        Text("Navigate")
                                    }
                                    OutlinedButton(onClick = { onOpenDetail(destinationId) }) {
                                        Text("Details")
                                    }
                                }
                            }
                        }
                    }

                    LazyColumn(
                        verticalArrangement = Arrangement.spacedBy(6.dp),
                        modifier = Modifier.weight(1f)
                    ) {
                        items(markers) { m ->
                            Card(
                                shape = RoundedCornerShape(10.dp),
                                colors = CardDefaults.cardColors(
                                    containerColor = if (state.selectedMarker == m) MaterialTheme.colorScheme.primaryContainer else MaterialTheme.colorScheme.surface
                                ),
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .clickable { viewModel.selectMarker(m) }
                            ) {
                                Row(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .padding(10.dp),
                                    horizontalArrangement = Arrangement.SpaceBetween,
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Column(modifier = Modifier.weight(1f)) {
                                        Text(m.name, style = MaterialTheme.typography.bodyMedium, fontWeight = FontWeight.SemiBold)
                                        Text(
                                            "${m.type.replaceFirstChar { it.uppercase() }} • ${String.format("%.1f", m.distanceFromCenterKm)} km",
                                            style = MaterialTheme.typography.bodySmall,
                                            color = MaterialTheme.colorScheme.onSurfaceVariant
                                        )
                                    }
                                    Icon(Icons.Default.Place, contentDescription = null, tint = MaterialTheme.colorScheme.primary)
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun LegendDot(color: androidx.compose.ui.graphics.Color, label: String) {
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
        Canvas(modifier = Modifier.size(10.dp)) { drawCircle(color = color) }
        Text(label, style = MaterialTheme.typography.labelSmall)
    }
}
