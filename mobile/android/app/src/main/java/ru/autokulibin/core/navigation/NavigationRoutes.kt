//
//  NavigationRoutes.kt
//  AutoKulibin
//
//  Centralised navigation routes and deep-link parsing for the entire app.
//  Both the tab bar and deep-link handlers reference this enum to stay
//  in sync.
//

package ru.autokulibin.core.navigation

import android.net.Uri

/**
 * The set of deep-linkable routes recognised by the app.
 *
 * Each enum entry carries the resource `id` needed to drive the
 * destination composable.
 */
sealed class NavRoute(val route: String, val routeTemplate: String) {
    /** Open the diagnosis input for [carId] (diagnosis flow). */
    data class DiagnosisInput(val carId: String) : NavRoute("diagnosis/input/$carId", "diagnosis/input/{carId}")

    /** Open the diagnosis detail for [id]. */
    data class Diagnosis(val id: String) : NavRoute("diagnosis/$id", "diagnosis/{id}")

    /** Open the parts detail for [id]. */
    data class Parts(val id: String) : NavRoute("parts/$id", "parts/{id}")

    /** Open the tech card detail for [id]. */
    data class TechCard(val id: String) : NavRoute("techcard/$id", "techcard/{id}")

    companion object {
        /** Parses a deep-link [Uri] into a [NavRoute]. */
        fun from(uri: Uri): NavRoute? {
            return when {
                uri.pathSegments.size >= 3 && uri.pathSegments[0] == "diagnosis" && uri.pathSegments[1] == "input" ->
                    DiagnosisInput(uri.pathSegments[2])

                uri.pathSegments.size >= 2 && uri.pathSegments[0] == "diagnosis" ->
                    Diagnosis(uri.pathSegments[1])

                uri.pathSegments.size >= 2 && uri.pathSegments[0] == "parts" ->
                    Parts(uri.pathSegments[1])

                uri.pathSegments.size >= 2 && uri.pathSegments[0] == "techcard" ->
                    TechCard(uri.pathSegments[1])

                else -> null
            }
        }
    }
}

/**
 * Routes that correspond to the five bottom navigation tabs.
 */
sealed class BottomNavItem(
    val route: String,
    val label: String,
    val icon: Int  // drawable resource id
) {
    /** Diagnosis Home. */
    object Diagnosis : BottomNavItem("diagnosis", "Diagnosis", 0)

    /** Parts Search. */
    object Parts : BottomNavItem("parts", "Parts", 0)

    /** My Cars. */
    object Cars : BottomNavItem("cars", "My Cars", 0)

    /** Tech Cards. */
    object TechCards : BottomNavItem("tech-cards", "Tech Cards", 0)

    /** Profile / Settings. */
    object Profile : BottomNavItem("profile", "Profile", 0)

    companion object {
        val all: List<BottomNavItem> = listOf(
            Diagnosis,
            Parts,
            Cars,
            TechCards,
            Profile
        )
    }
}
