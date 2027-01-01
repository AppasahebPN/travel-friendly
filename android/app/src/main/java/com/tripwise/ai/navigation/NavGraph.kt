package com.tripwise.ai.navigation

import androidx.compose.runtime.*
import androidx.navigation.NavHostController
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.navArgument
import com.tripwise.ai.data.model.TripPreferencesRequest
import com.tripwise.ai.data.repository.TripRepository
import com.tripwise.ai.ui.screens.*
import com.tripwise.ai.ui.viewmodels.*

@Composable
fun TripWiseNavGraph(
    navController: NavHostController,
    repository: TripRepository,
    startDestination: String = Screen.Splash.route
) {
    // Shared ViewModels
    val homeViewModel = remember { HomeViewModel(repository) }
    val exploreViewModel = remember { ExploreViewModel(repository) }
    val comparisonViewModel = remember { ComparisonViewModel(repository) }
    val preferencesViewModel = remember { PreferencesViewModel() }
    val recommendationsViewModel = remember { RecommendationsViewModel(repository) }
    val detailViewModel = remember { DestinationDetailViewModel(repository) }
    val itineraryViewModel = remember { ItineraryViewModel(repository) }
    val budgetViewModel = remember { BudgetViewModel(repository) }
    val expenseTrackerViewModel = remember { ExpenseTrackerViewModel(repository) }
    val aiAssistantViewModel = remember { AIAssistantViewModel(repository) }
    val tripMapViewModel = remember { TripMapViewModel(repository) }
    val transportViewModel = remember { TransportViewModel(repository) }
    val savedTripsViewModel = remember { SavedTripsViewModel(repository) }

    var lastPreferences by remember {
        mutableStateOf(
            TripPreferencesRequest(
                originCity = "New Delhi",
                budgetAmount = 15000.0,
                travelerCount = 2,
                durationDays = 3
            )
        )
    }

    NavHost(
        navController = navController,
        startDestination = startDestination
    ) {
        // 1. Splash & Onboarding
        composable(Screen.Splash.route) {
            SplashScreen(
                onSplashFinished = {
                    navController.navigate(Screen.Home.route) {
                        popUpTo(Screen.Splash.route) { inclusive = true }
                    }
                }
            )
        }

        composable(Screen.Onboarding.route) {
            OnboardingScreen(
                onContinue = {
                    navController.navigate(Screen.Home.route) {
                        popUpTo(Screen.Onboarding.route) { inclusive = true }
                    }
                },
                onGuestBrowse = {
                    navController.navigate(Screen.Home.route) {
                        popUpTo(Screen.Onboarding.route) { inclusive = true }
                    }
                }
            )
        }

        // 2. Home
        composable(Screen.Home.route) {
            HomeScreen(
                viewModel = homeViewModel,
                onPlanTripClick = {
                    val chosenOrigin = homeViewModel.selectedOrigin.value
                    preferencesViewModel.updateOrigin(chosenOrigin)
                    lastPreferences = lastPreferences.copy(originCity = chosenOrigin)
                    navController.navigate(Screen.Preferences.route)
                },
                onExploreClick = { navController.navigate(Screen.Explore.route) },
                onDestinationClick = { id -> navController.navigate(Screen.DestinationDetail.createRoute(id)) },
                onHiddenGemsClick = { navController.navigate(Screen.HiddenGems.route) },
                onSavedTripsClick = { navController.navigate(Screen.SavedTrips.route) },
                onProfileClick = { navController.navigate(Screen.Profile.route) }
            )
        }

        // Explore Destinations (search, filters, hidden gems, list/map, compare selection)
        composable(Screen.Explore.route) {
            ExploreDestinationsScreen(
                viewModel = exploreViewModel,
                onNavigateBack = { navController.popBackStack() },
                onDestinationClick = { id -> navController.navigate(Screen.DestinationDetail.createRoute(id)) },
                onCompareClick = { ids -> navController.navigate(Screen.Comparison.createRoute(ids)) },
                onHiddenGemsClick = { navController.navigate(Screen.HiddenGems.route) }
            )
        }

        // Destination Comparison
        composable(
            route = Screen.Comparison.route,
            arguments = listOf(navArgument("ids") { type = NavType.StringType })
        ) { backStackEntry ->
            val raw = backStackEntry.arguments?.getString("ids").orEmpty()
            val ids = raw.split(",").mapNotNull { it.trim().toIntOrNull() }
            DestinationComparisonScreen(
                ids = ids,
                originCity = lastPreferences.originCity,
                viewModel = comparisonViewModel,
                onNavigateBack = { navController.popBackStack() },
                onDestinationClick = { id -> navController.navigate(Screen.DestinationDetail.createRoute(id)) }
            )
        }

        // 3. Preferences
        composable(Screen.Preferences.route) {
            PreferencesScreen(
                viewModel = preferencesViewModel,
                onNavigateBack = { navController.popBackStack() },
                onPreferencesSubmitted = { prefs ->
                    lastPreferences = prefs
                    recommendationsViewModel.loadRecommendations(prefs)
                    navController.navigate(Screen.Recommendations.route)
                }
            )
        }

        // 4. Recommendations
        composable(Screen.Recommendations.route) {
            RecommendationsScreen(
                viewModel = recommendationsViewModel,
                onNavigateBack = { navController.popBackStack() },
                onRetry = { recommendationsViewModel.loadRecommendations(lastPreferences) },
                onDestinationClick = { id -> navController.navigate(Screen.DestinationDetail.createRoute(id)) },
                onGenerateItineraryClick = { id -> navController.navigate(Screen.Itinerary.createRoute(id)) }
            )
        }

        // 5. Destination Detail
        composable(
            route = Screen.DestinationDetail.route,
            arguments = listOf(navArgument("destinationId") { type = NavType.IntType })
        ) { backStackEntry ->
            val id = backStackEntry.arguments?.getInt("destinationId") ?: 1
            DestinationDetailScreen(
                destinationId = id,
                viewModel = detailViewModel,
                onNavigateBack = { navController.popBackStack() },
                onPlanItineraryClick = { destId -> navController.navigate(Screen.Itinerary.createRoute(destId)) },
                onViewBudgetClick = { destId -> navController.navigate(Screen.BudgetDashboard.createRoute(destId)) },
                onViewTransportClick = { destId -> navController.navigate(Screen.TransportComparison.createRoute(destId)) },
                onViewAccommodationsClick = { destId -> navController.navigate(Screen.Accommodation.createRoute(destId)) },
                onViewMapClick = { destId -> navController.navigate(Screen.TripMap.createRoute(destId)) },
                onAskAiClick = { destId -> navController.navigate(Screen.AIAssistant.createRoute(destId)) }
            )
        }

        // 6. Itinerary
        composable(
            route = Screen.Itinerary.route,
            arguments = listOf(navArgument("destinationId") { type = NavType.IntType })
        ) { backStackEntry ->
            val id = backStackEntry.arguments?.getInt("destinationId") ?: 1
            ItineraryScreen(
                destinationId = id,
                preferences = lastPreferences,
                viewModel = itineraryViewModel,
                onNavigateBack = { navController.popBackStack() },
                onViewBudgetClick = { destId -> navController.navigate(Screen.BudgetDashboard.createRoute(destId)) },
                onViewMapClick = { destId -> navController.navigate(Screen.TripMap.createRoute(destId)) },
                onAskAiClick = { destId -> navController.navigate(Screen.AIAssistant.createRoute(destId)) },
                onOpenExpensesClick = { destId -> navController.navigate(Screen.ExpenseTracker.createRoute(destId, 0L)) }
            )
        }

        // 7. Budget Dashboard
        composable(
            route = Screen.BudgetDashboard.route,
            arguments = listOf(navArgument("destinationId") { type = NavType.IntType })
        ) { backStackEntry ->
            val id = backStackEntry.arguments?.getInt("destinationId") ?: 1
            BudgetDashboardScreen(
                destinationId = id,
                viewModel = budgetViewModel,
                preferences = lastPreferences,
                onNavigateBack = { navController.popBackStack() },
                onOpenExpensesClick = { destId -> navController.navigate(Screen.ExpenseTracker.createRoute(destId, 0L)) }
            )
        }

        // Expense Tracker
        composable(
            route = Screen.ExpenseTracker.route,
            arguments = listOf(
                navArgument("destinationId") { type = NavType.IntType },
                navArgument("tripLocalId") { type = NavType.LongType }
            )
        ) { backStackEntry ->
            val destId = backStackEntry.arguments?.getInt("destinationId") ?: 1
            val tripLocalId = backStackEntry.arguments?.getLong("tripLocalId") ?: 0L
            ExpenseTrackerScreen(
                destinationId = destId,
                tripLocalId = tripLocalId,
                preferences = lastPreferences,
                viewModel = expenseTrackerViewModel,
                onNavigateBack = { navController.popBackStack() }
            )
        }

        // AI Travel Assistant
        composable(
            route = Screen.AIAssistant.route,
            arguments = listOf(navArgument("destinationId") { type = NavType.IntType })
        ) { backStackEntry ->
            val destId = backStackEntry.arguments?.getInt("destinationId") ?: 1
            AIAssistantScreen(
                destinationId = destId,
                preferences = lastPreferences,
                viewModel = aiAssistantViewModel,
                onNavigateBack = { navController.popBackStack() }
            )
        }

        // Interactive Trip Map
        composable(
            route = Screen.TripMap.route,
            arguments = listOf(navArgument("destinationId") { type = NavType.IntType })
        ) { backStackEntry ->
            val destId = backStackEntry.arguments?.getInt("destinationId") ?: 1
            TripMapScreen(
                destinationId = destId,
                viewModel = tripMapViewModel,
                onNavigateBack = { navController.popBackStack() },
                onOpenDetail = { dId -> navController.navigate(Screen.DestinationDetail.createRoute(dId)) }
            )
        }

        // 8. Transport Comparison
        composable(
            route = Screen.TransportComparison.route,
            arguments = listOf(navArgument("destinationId") { type = NavType.IntType })
        ) { backStackEntry ->
            val id = backStackEntry.arguments?.getInt("destinationId") ?: 1
            TransportComparisonScreen(
                destinationId = id,
                originCity = lastPreferences.originCity,
                viewModel = transportViewModel,
                onNavigateBack = { navController.popBackStack() }
            )
        }

        // 9. Accommodation
        composable(
            route = Screen.Accommodation.route,
            arguments = listOf(navArgument("destinationId") { type = NavType.IntType })
        ) { backStackEntry ->
            val id = backStackEntry.arguments?.getInt("destinationId") ?: 1
            AccommodationScreen(
                destinationId = id,
                viewModel = detailViewModel,
                onNavigateBack = { navController.popBackStack() }
            )
        }

        // 10. Hidden Gems
        composable(Screen.HiddenGems.route) {
            HiddenGemsScreen(
                viewModel = homeViewModel,
                onNavigateBack = { navController.popBackStack() },
                onDestinationClick = { id -> navController.navigate(Screen.DestinationDetail.createRoute(id)) }
            )
        }

        // 11. Saved Trips
        composable(Screen.SavedTrips.route) {
            SavedTripsScreen(
                viewModel = savedTripsViewModel,
                onNavigateBack = { navController.popBackStack() },
                onPlanTripClick = { navController.navigate(Screen.Preferences.route) },
                onTripClick = { destId -> navController.navigate(Screen.Itinerary.createRoute(destId)) },
                onExpensesClick = { destId, localId ->
                    navController.navigate(Screen.ExpenseTracker.createRoute(destId, localId))
                },
                onMapClick = { destId -> navController.navigate(Screen.TripMap.createRoute(destId)) }
            )
        }

        // 12. Profile
        composable(Screen.Profile.route) {
            ProfileScreen(
                repository = repository,
                onNavigateBack = { navController.popBackStack() }
            )
        }
    }
}
