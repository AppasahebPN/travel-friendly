package com.tripwise.ai.navigation

sealed class Screen(val route: String) {
    object Splash : Screen("splash")
    object Onboarding : Screen("onboarding")
    object Home : Screen("home")
    object Explore : Screen("explore")
    object Comparison : Screen("comparison/{ids}") {
        fun createRoute(ids: List<Int>) = "comparison/${ids.joinToString(",")}"
    }
    object Preferences : Screen("preferences")
    object Recommendations : Screen("recommendations")
    object DestinationDetail : Screen("destination_detail/{destinationId}") {
        fun createRoute(destinationId: Int) = "destination_detail/$destinationId"
    }
    object Itinerary : Screen("itinerary/{destinationId}") {
        fun createRoute(destinationId: Int) = "itinerary/$destinationId"
    }
    object BudgetDashboard : Screen("budget_dashboard/{destinationId}") {
        fun createRoute(destinationId: Int) = "budget_dashboard/$destinationId"
    }
    object ExpenseTracker : Screen("expense_tracker/{destinationId}/{tripLocalId}") {
        fun createRoute(destinationId: Int, tripLocalId: Long = 0L) =
            "expense_tracker/$destinationId/$tripLocalId"
    }
    object AIAssistant : Screen("ai_assistant/{destinationId}") {
        fun createRoute(destinationId: Int) = "ai_assistant/$destinationId"
    }
    object TripMap : Screen("trip_map/{destinationId}") {
        fun createRoute(destinationId: Int) = "trip_map/$destinationId"
    }
    object TransportComparison : Screen("transport_comparison/{destinationId}") {
        fun createRoute(destinationId: Int) = "transport_comparison/$destinationId"
    }
    object Accommodation : Screen("accommodation/{destinationId}") {
        fun createRoute(destinationId: Int) = "accommodation/$destinationId"
    }
    object HiddenGems : Screen("hidden_gems")
    object SavedTrips : Screen("saved_trips")
    object Profile : Screen("profile")
}
