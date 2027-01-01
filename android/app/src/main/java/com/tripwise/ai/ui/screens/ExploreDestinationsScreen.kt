package com.tripwise.ai.ui.screens

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectTapGestures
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
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.tripwise.ai.components.*
import com.tripwise.ai.data.model.DestinationBrief
import com.tripwise.ai.theme.*
import com.tripwise.ai.ui.viewmodels.ExploreFilterState
import com.tripwise.ai.ui.viewmodels.ExploreUiState
import com.tripwise.ai.ui.viewmodels.ExploreViewModel
import kotlin.math.hypot

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun ExploreDestinationsScreen(
    viewModel: ExploreViewModel,
    onNavigateBack: () -> Unit,
    onDestinationClick: (Int) -> Unit,
    onCompareClick: (List<Int>) -> Unit,
    onHiddenGemsClick: () -> Unit
) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()
    val filters by viewModel.filters.collectAsStateWithLifecycle()
    var showFilters by remember { mutableStateOf(false) }

    val regions = listOf("North India", "South India", "Northeast India", "West India", "Central India", "East India")
    val interests = listOf("nature", "mountain", "waterfall", "beach", "historical", "wildlife", "trekking", "cultural", "budget")
    val budgets = listOf(1500L to "≤₹1.5k/day", 2000L to "≤₹2k/day", 2500L to "≤₹2.5k/day")
    val durations = listOf(2 to "≤2d", 3 to "≤3d", 5 to "≤5d")
    val seasons = listOf(1 to "Jan", 3 to "Mar", 6 to "Jun", 10 to "Oct", 11 to "Nov", 12 to "Dec")

    Scaffold(
        topBar = {
            TripWiseTopBar(
                title = "Explore Destinations",
                canNavigateBack = true,
                onNavigateBack = onNavigateBack,
                actions = {
                    IconButton(onClick = { viewModel.toggleMapView(!filters.isMapView) }) {
                        Icon(
                            imageVector = if (filters.isMapView) Icons.Default.ViewList else Icons.Default.Map,
                            contentDescription = if (filters.isMapView) "List View" else "Map View",
                            tint = WarmSandSurface
                        )
                    }
                    IconButton(onClick = onHiddenGemsClick) {
                        Icon(
                            imageVector = Icons.Default.Diamond,
                            contentDescription = "Hidden Gems",
                            tint = GoldAccent
                        )
                    }
                }
            )
        },
        floatingActionButton = {
            if (filters.compareIds.size >= 2) {
                ExtendedFloatingActionButton(
                    onClick = { onCompareClick(filters.compareIds) },
                    containerColor = MaterialTheme.colorScheme.primary,
                    contentColor = MaterialTheme.colorScheme.onPrimary,
                    icon = { Icon(Icons.Default.CompareArrows, contentDescription = null) },
                    text = { Text("Compare (${filters.compareIds.size})") }
                )
            }
        },
        containerColor = MaterialTheme.colorScheme.background
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(horizontal = Dimens.SpaceMedium)
        ) {
            Spacer(modifier = Modifier.height(Dimens.SpaceSmall))

            OutlinedTextField(
                value = filters.query,
                onValueChange = { viewModel.updateQuery(it) },
                placeholder = { Text("Search city, state, or region...") },
                leadingIcon = { Icon(Icons.Default.Search, contentDescription = null) },
                trailingIcon = {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        if (filters.query.isNotEmpty()) {
                            IconButton(onClick = { viewModel.updateQuery("") }) {
                                Icon(Icons.Default.Clear, contentDescription = "Clear search")
                            }
                        }
                        IconButton(onClick = { showFilters = !showFilters }) {
                            Icon(
                                imageVector = Icons.Default.Tune,
                                contentDescription = "Toggle filters",
                                tint = if (showFilters) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant
                            )
                        }
                    }
                },
                singleLine = true,
                shape = RoundedCornerShape(14.dp),
                modifier = Modifier.fillMaxWidth()
            )

            Spacer(modifier = Modifier.height(8.dp))

            // Quick chips row
            LazyRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                item {
                    FilterChip(
                        selected = filters.hiddenGemsOnly,
                        onClick = { viewModel.toggleHiddenGemsOnly() },
                        leadingIcon = { Icon(Icons.Default.Diamond, contentDescription = null, modifier = Modifier.size(16.dp)) },
                        label = { Text("Hidden Gems") }
                    )
                }
                item {
                    FilterChip(
                        selected = filters.sortBy == "budget_asc",
                        onClick = {
                            viewModel.setSortBy(if (filters.sortBy == "budget_asc") "name" else "budget_asc")
                        },
                        label = { Text("Lowest Budget") }
                    )
                }
                items(regions) { region ->
                    FilterChip(
                        selected = filters.selectedRegion == region,
                        onClick = {
                            viewModel.selectRegion(if (filters.selectedRegion == region) null else region)
                        },
                        label = { Text(region.removeSuffix(" India")) }
                    )
                }
            }

            if (showFilters) {
                ExpandableExploreFilters(
                    filters = filters,
                    interests = interests,
                    budgets = budgets,
                    durations = durations,
                    seasons = seasons,
                    onStateChange = { viewModel.selectState(it) },
                    onInterestSelected = { viewModel.selectInterest(it) },
                    onBudgetSelected = { viewModel.selectMaxBudgetInr(it) },
                    onDurationSelected = { viewModel.selectMaxDuration(it) },
                    onMonthSelected = { viewModel.selectSeasonMonth(it) },
                    onClear = { viewModel.clearFilters() }
                )
            }

            Spacer(modifier = Modifier.height(8.dp))

            when (val state = uiState) {
                is ExploreUiState.Loading -> LoadingView(message = "Loading curated destinations...")
                is ExploreUiState.Error -> ErrorView(
                    message = state.message,
                    onRetry = { viewModel.loadDestinations() }
                )
                is ExploreUiState.Success -> {
                    if (state.destinations.isEmpty()) {
                        EmptyStateView(
                            title = "No matching destinations",
                            description = "Try clearing a filter or broadening your budget/season criteria.",
                            actionLabel = "Clear Filters",
                            onAction = { viewModel.clearFilters() }
                        )
                    } else {
                        Text(
                            text = "${state.totalCount} destination(s) • Tap up to 3 to compare (${filters.compareIds.size}/3)",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                        Spacer(modifier = Modifier.height(8.dp))

                        if (filters.isMapView) {
                            IndiaOverviewMapView(
                                destinations = state.destinations,
                                onDestinationClick = onDestinationClick,
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .weight(1f)
                            )
                        } else {
                            LazyColumn(
                                verticalArrangement = Arrangement.spacedBy(Dimens.SpaceSmall),
                                modifier = Modifier.fillMaxSize()
                            ) {
                                items(state.destinations, key = { it.id }) { dest ->
                                    ExploreDestinationCard(
                                        dest = dest,
                                        isSelectedForCompare = filters.compareIds.contains(dest.id),
                                        canSelectMore = filters.compareIds.size < 3,
                                        onToggleCompare = { viewModel.toggleCompareSelection(dest.id) },
                                        onClick = { onDestinationClick(dest.id) }
                                    )
                                }
                                item { Spacer(modifier = Modifier.height(84.dp)) }
                            }
                        }
                    }
                }
            }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun ExpandableExploreFilters(
    filters: ExploreFilterState,
    interests: List<String>,
    budgets: List<Pair<Long, String>>,
    durations: List<Pair<Int, String>>,
    seasons: List<Pair<Int, String>>,
    onStateChange: (String?) -> Unit,
    onInterestSelected: (String?) -> Unit,
    onBudgetSelected: (Long?) -> Unit,
    onDurationSelected: (Int?) -> Unit,
    onMonthSelected: (Int?) -> Unit,
    onClear: () -> Unit
) {
    Card(
        shape = RoundedCornerShape(12.dp),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
        modifier = Modifier
            .fillMaxWidth()
            .padding(top = 8.dp)
    ) {
        Column(
            modifier = Modifier.padding(12.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text("Filters", style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.Bold)
                TextButton(onClick = onClear) { Text("Reset") }
            }

            OutlinedTextField(
                value = filters.selectedState ?: "",
                onValueChange = { onStateChange(it.ifBlank { null }) },
                label = { Text("State (e.g. Kerala, Rajasthan)") },
                singleLine = true,
                modifier = Modifier.fillMaxWidth()
            )

            Text("Daily Budget & Duration", style = MaterialTheme.typography.labelMedium)
            FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                budgets.forEach { (amt, label) ->
                    FilterChip(
                        selected = filters.maxDailyBudgetInr == amt,
                        onClick = { onBudgetSelected(if (filters.maxDailyBudgetInr == amt) null else amt) },
                        label = { Text(label) }
                    )
                }
                durations.forEach { (days, label) ->
                    FilterChip(
                        selected = filters.maxDurationDays == days,
                        onClick = { onDurationSelected(if (filters.maxDurationDays == days) null else days) },
                        label = { Text(label) }
                    )
                }
            }

            Text("Season Month", style = MaterialTheme.typography.labelMedium)
            FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                seasons.forEach { (m, label) ->
                    FilterChip(
                        selected = filters.selectedMonth == m,
                        onClick = { onMonthSelected(if (filters.selectedMonth == m) null else m) },
                        label = { Text(label) }
                    )
                }
            }

            Text("Interests", style = MaterialTheme.typography.labelMedium)
            FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                interests.forEach { tag ->
                    FilterChip(
                        selected = filters.selectedInterest == tag,
                        onClick = { onInterestSelected(if (filters.selectedInterest == tag) null else tag) },
                        label = { Text(tag.replaceFirstChar { it.uppercase() }) }
                    )
                }
            }
        }
    }
}

@Composable
private fun ExploreDestinationCard(
    dest: DestinationBrief,
    isSelectedForCompare: Boolean,
    canSelectMore: Boolean,
    onToggleCompare: () -> Unit,
    onClick: () -> Unit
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
                verticalAlignment = Alignment.Top
            ) {
                Column(modifier = Modifier.weight(1f)) {
                    Text(
                        text = dest.name,
                        style = MaterialTheme.typography.titleMedium.copy(fontWeight = FontWeight.Bold),
                        color = MaterialTheme.colorScheme.onSurface
                    )
                    Text(
                        text = "${dest.state} • ${dest.region ?: "India"} • ${dest.destinationType.replace('_', ' ').replaceFirstChar { it.uppercase() }}",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
                IconButton(
                    onClick = onToggleCompare,
                    enabled = isSelectedForCompare || canSelectMore
                ) {
                    Icon(
                        imageVector = if (isSelectedForCompare) Icons.Default.CheckBox else Icons.Default.CheckBoxOutlineBlank,
                        contentDescription = "Select for comparison",
                        tint = if (isSelectedForCompare) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            }

            Spacer(modifier = Modifier.height(6.dp))
            Text(
                text = dest.description,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                maxLines = 2
            )

            Spacer(modifier = Modifier.height(8.dp))
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    DurationBadge(days = dest.averageRecommendedDays)
                    if (dest.isHiddenGem) HiddenGemBadge()
                }
                PriceBadge(displayAmount = "${formatInrFromPaise(dest.averageDailyBudgetPaise)}/day est.")
            }
        }
    }
}

@Composable
private fun IndiaOverviewMapView(
    destinations: List<DestinationBrief>,
    onDestinationClick: (Int) -> Unit,
    modifier: Modifier = Modifier
) {
    var selected by remember(destinations) { mutableStateOf(destinations.firstOrNull()) }
    val valid = destinations.filter { it.latitude != 0.0 && it.longitude != 0.0 }
    val minLat = 7.0
    val maxLat = 36.0
    val minLon = 68.0
    val maxLon = 97.0

    val bg = MaterialTheme.colorScheme.surfaceVariant
    val gridColor = MaterialTheme.colorScheme.outline.copy(alpha = 0.4f)
    val pinColor = MaterialTheme.colorScheme.primary
    val gemColor = GoldAccent
    val selectedColor = TerracottaAccent

    Column(modifier = modifier, verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .weight(1f)
                .background(bg, RoundedCornerShape(16.dp))
        ) {
            Canvas(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(16.dp)
                    .pointerInput(valid) {
                        detectTapGestures { tap ->
                            val w = size.width.toFloat()
                            val h = size.height.toFloat()
                            val closest = valid.minByOrNull { d ->
                                val x = ((d.longitude - minLon) / (maxLon - minLon)).toFloat() * w
                                val y = ((maxLat - d.latitude) / (maxLat - minLat)).toFloat() * h
                                hypot(tap.x - x, tap.y - y)
                            }
                            if (closest != null) selected = closest
                        }
                    }
            ) {
                val w = size.width
                val h = size.height
                // Coordinate grid lines
                for (i in 0..4) {
                    val y = h * i / 4f
                    drawLine(gridColor, Offset(0f, y), Offset(w, y), strokeWidth = 1f)
                    val x = w * i / 4f
                    drawLine(gridColor, Offset(x, 0f), Offset(x, h), strokeWidth = 1f)
                }
                valid.forEach { d ->
                    val x = ((d.longitude - minLon) / (maxLon - minLon)).toFloat().coerceIn(0f, 1f) * w
                    val y = ((maxLat - d.latitude) / (maxLat - minLat)).toFloat().coerceIn(0f, 1f) * h
                    val isSel = selected?.id == d.id
                    drawCircle(
                        color = when {
                            isSel -> selectedColor
                            d.isHiddenGem -> gemColor
                            else -> pinColor
                        },
                        radius = if (isSel) 18f else 11f,
                        center = Offset(x, y)
                    )
                }
            }
            Text(
                text = "India Coordinate View (${valid.size} pins) • © OpenStreetMap compatible",
                style = MaterialTheme.typography.labelSmall.copy(fontSize = 10.sp),
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier
                    .align(Alignment.BottomStart)
                    .padding(10.dp)
            )
        }

        selected?.let { dest ->
            Card(
                shape = RoundedCornerShape(12.dp),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable { onDestinationClick(dest.id) }
            ) {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(12.dp),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Column(modifier = Modifier.weight(1f)) {
                        Text(dest.name, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
                        Text(
                            "${dest.state} • ${dest.averageRecommendedDays} days • ${formatInrFromPaise(dest.averageDailyBudgetPaise)}/day est.",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                    Button(onClick = { onDestinationClick(dest.id) }) { Text("Open") }
                }
            }
        }
        Spacer(modifier = Modifier.height(8.dp))
    }
}
