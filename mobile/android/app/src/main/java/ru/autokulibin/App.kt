//
//  App.kt
//  AutoKulibin
//
//  Main entry point for the Android application.
//  Implements Navigation Compose + BottomNavigation with 5 tabs.
//

package ru.autokulibin

import android.app.Application
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import android.net.Uri
import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material.icons.outlined.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.tooling.preview.Preview
import androidx.navigation.NavController
import androidx.navigation.NavGraphBuilder
import androidx.navigation.NavHost
import androidx.navigation.NavType
import androidx.navigation.compose.*
import androidx.navigation.navArgument
import ru.autokulibin.core.designsystem.AutoKulibinTheme
import ru.autokulibin.core.navigation.BottomNavItem
import ru.autokulibin.core.navigation.NavRoute
import ru.autokulibin.screens.auth.LoginScreen
import ru.autokulibin.screens.garage.GarageScreen
import ru.autokulibin.screens.garage.AddCarScreen
import ru.autokulibin.screens.garage.AddCarMode
import ru.autokulibin.screens.diagnosis.DiagnosisStartScreen
import ru.autokulibin.screens.diagnosis.DiagnosisInputScreen
import ru.autokulibin.screens.diagnosis.DiagnosisStreamingScreen
import ru.autokulibin.screens.diagnosis.DiagnosisResultScreen
import ru.autokulibin.screens.diagnosis.DiagnosisHistoryScreen
import ru.autokulibin.screens.parts.PartsSearchScreen
import ru.autokulibin.screens.parts.PartsDetailScreen
import ru.autokulibin.screens.parts.CollectionsScreen
import ru.autokulibin.screens.techcards.TechCardListScreen
import ru.autokulibin.screens.techcards.TechCardDetailScreen
import ru.autokulibin.screens.billing.PaymentFlowScreen
import ru.autokulibin.screens.billing.PaymentResultScreen
import ru.autokulibin.screens.profile.ProfileScreen
import ru.autokulibin.core.models.CarItem
import ru.autokulibin.core.models.DiagnosisResult
import ru.autokulibin.core.models.DiagnosisHistoryItem

// ------------------------------------------------------------------
// Application class
// ------------------------------------------------------------------

/**
 * Main application class.
 *
 * In production this is where dependency injection (Hilt/Koin) is initialised.
 */
class App : Application() {

    override fun onCreate() {
        super.onCreate()
        // TODO: Initialise dependency injection container here.
        //   Hilt: @HiltAndroidApp on this class (no onCreate needed).
        //   Koin: startKoin { androidContext(this@App); modules(...) }
    }
}

// ------------------------------------------------------------------
// Activity entry point
// ------------------------------------------------------------------

/** Main activity — sets up the Compose UI. */
class MainActivity : ComponentActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()

        // Extract deep link from the Intent (used when launched from a deep link).
        val deepLink = intent?.data

        setContent {
            AutoKulibinTheme {
                Surface(
                    modifier = Modifier.fillMaxSize(),
                    color = MaterialTheme.colorScheme.background
                ) {
                    AutoKulibinApp(deepLink = deepLink)
                }
            }
        }
    }
}

// ------------------------------------------------------------------
// Bottom navigation icon map
// ------------------------------------------------------------------

/**
 * Maps [BottomNavItem] to Material 3 icon resources.
 * Uses outlined icons when the tab is unselected, filled icons when selected.
 */
@Composable
fun BottomNavItem.icon(isSelected: Boolean): ImageVector {
    return if (isSelected) {
        when (this) {
            BottomNavItem.Diagnosis -> Icons.Filled.Search
            BottomNavItem.Parts -> Icons.Filled.Build
            BottomNavItem.Cars -> Icons.Filled.DirectionsCar
            BottomNavItem.TechCards -> Icons.Filled.Note
            BottomNavItem.Profile -> Icons.Filled.Person
        }
    } else {
        when (this) {
            BottomNavItem.Diagnosis -> Icons.Outlined.Search
            BottomNavItem.Parts -> Icons.Outlined.Build
            BottomNavItem.Cars -> Icons.Outlined.DirectionsCar
            BottomNavItem.TechCards -> Icons.Outlined.Note
            BottomNavItem.Profile -> Icons.Outlined.Person
        }
    }
}

// ------------------------------------------------------------------
// NavHost extension for typed navigation
// ------------------------------------------------------------------

/**
 * Registers a route with path arguments that maps a deep link to a
 * typed [NavRoute].
 *
 * Example:
 * ```kotlin
 * navHost.diagnosticDetail("diagnosis") { id -> /* navigate to diagnosis detail */ }
 * ```
 */
private fun NavGraphBuilder.diagnosticDetail(
    routeName: String,
    content: @Composable (String) -> Unit
) {
    composable(
        route = "$routeName/{$NAV_ID}",
        arguments = listOf(navArgument(NAV_ID) { type = NavType.StringType })
    ) { backStackEntry ->
        content(backStackEntry.arguments?.getString(NAV_ID) ?: "")
    }
}

private const val NAV_ID = "id"

// ------------------------------------------------------------------
// Main app composable
// ------------------------------------------------------------------

@Composable
fun AutoKulibinApp(
    deepLink: Uri? = null
) {
    val navController = rememberNavController()
    // Track the start destination (selected tab).
    var startDestination by remember { mutableStateOf(BottomNavItem.Diagnosis.route) }
    // Auth state
    var isLoggedIn by remember { mutableStateOf(false) }

    // Handle deep link on first composition.
    LaunchedEffect(deepLink) {
        deepLink?.let { uri ->
            navigateFromDeepLink(navController, uri)
        }
    }

    // If not logged in, show login screen; otherwise show the main app.
    if (!isLoggedIn) {
        LoginScreen(onLoginSuccess = { isLoggedIn = true })
    } else {
        Scaffold(
            bottomBar = {
                BottomNavigationBar(navController, onTabSelected = { route ->
                    startDestination = route
                })
            }
        ) { padding ->
            NavHost(
                navController = navController,
                startDestination = startDestination,
                modifier = Modifier.padding(
                    start = padding.calculateStartPadding(LocalLayoutDirection.current),
                    end = padding.calculateEndPadding(LocalLayoutDirection.current),
                    top = padding.calculateTopPadding(),
                    bottom = padding.calculateBottomPadding()
                )
            ) {
                // Tabs (no path arguments)
                composable(BottomNavItem.Diagnosis.route) {
                    DiagnosisStartScreen(onDiagnose = { car ->
                        navController.navigate("diagnosis/input/${car.id}")
                    })
                }
                composable(BottomNavItem.Parts.route) {
                    PartsSearchScreen(
                        onPartSelected = { id ->
                            navController.navigate("parts/$id")
                        },
                        onCollections = {
                            navController.navigate("collections")
                        }
                    )
                }
                composable(BottomNavItem.Cars.route) {
                    GarageScreen(
                        onAddCar = { navController.navigate("add_car") },
                        onDiagnose = { carId -> navController.navigate("diagnosis/input/$carId") }
                    )
                }
                composable(BottomNavItem.TechCards.route) {
                    TechCardListScreen()
                }
                composable(BottomNavItem.Profile.route) {
                    ProfileScreen(
                        onLogout = {
                            // Handle logout — in production would clear auth state
                        }
                    )
                }

                // Deep-link routes (with path arguments)
                // Diagnosis input with car ID
                composable("diagnosis/input/{carId}") { backStackEntry ->
                    val carId = backStackEntry.arguments?.getString("carId") ?: ""
                    // Mock car for navigation — in production would fetch from DB
                    val mockCar = CarItem(id = carId, make = "Авто", model = "", year = "")
                    DiagnosisInputScreen(
                        selectedCar = mockCar,
                        onSubmit = { result ->
                            navController.navigate("diagnosis/${result.id}")
                        }
                    )
                }
                diagnosticDetail("diagnosis") { id ->
                    // For now show a placeholder — in production, fetch diagnosis by ID
                    DiagnosisResultNav(id)
                }
                diagnosticDetail("parts") { id -> PartsDetailScreen(partId = id, onBack = { navController.popBackStack() }) }
                diagnosticDetail("techcard") { id -> TechCardDetailScreen(techcardId = id, onBack = { navController.popBackStack() }) }

                // Collections screen
                composable("collections") {
                    CollectionsScreen()
                }

                // Payment screens (MS-14, MS-15)
                composable("payment/{amount}") { backStackEntry ->
                    val amount = backStackEntry.arguments?.getString("amount")?.toDouble() ?: 0.0
                    PaymentFlowScreen(
                        amount = amount,
                        onPaymentComplete = { success ->
                            navController.popBackStack()
                            if (success) {
                                navController.navigate("payment_result/success")
                            }
                        },
                        onBack = { navController.popBackStack() }
                    )
                }
                composable("payment_result/{success}") { backStackEntry ->
                    val success = backStackEntry.arguments?.getString("success") == "success"
                    PaymentResultScreen(
                        paymentId = "pay-mock-001",
                        wasSuccessful = success,
                        onBack = { navController.popBackStack() }
                    )
                }

                // Add Car screen
                composable("add_car") {
                    AddCarScreen(mode = AddCarMode.Add, onSave = {
                        navController.popBackStack(BottomNavItem.Cars.route, false)
                    })
                }
            }
        }
    }
}

/**
 * Navigate from a deep link URI.
 * Switches to the correct tab and navigates to the detail route.
 */
private fun navigateFromDeepLink(navController: NavController, uri: Uri) {
    val route = NavRoute.from(uri) ?: return

    when (route) {
        is NavRoute.Diagnosis -> {
            // Navigate to diagnosis tab, then to the detail.
            navController.navigate(BottomNavItem.Diagnosis.route) {
                popUpTo(navController.graph.startDestinationId) { inclusive = true }
                launchSingleTop = true
            }
            navController.navigate("diagnosis/${route.id}")
        }
        is NavRoute.Parts -> {
            navController.navigate(BottomNavItem.Parts.route) {
                popUpTo(navController.graph.startDestinationId) { inclusive = true }
                launchSingleTop = true
            }
            navController.navigate("parts/${route.id}")
        }
        is NavRoute.TechCard -> {
            navController.navigate(BottomNavItem.TechCards.route) {
                popUpTo(navController.graph.startDestinationId) { inclusive = true }
                launchSingleTop = true
            }
            navController.navigate("techcard/${route.id}")
        }
    }
}

// ------------------------------------------------------------------
// Bottom navigation bar
// ------------------------------------------------------------------

@Composable
private fun BottomNavigationBar(
    navController: NavController,
    onTabSelected: (String) -> Unit = {}
) {
    NavigationBar {
        BottomNavItem.all.forEach { item ->
            val isSelected = navController.currentBackStackEntry?.destination?.route
                ?.startsWith(item.route) == true

            NavigationBarItem(
                selected = isSelected,
                onClick = {
                    onTabSelected(item.route)
                    if (isSelected) {
                        // Pop to the start of the back stack when tapping the selected tab.
                        navController.navigate(item.route) {
                            popUpTo(navController.graph.startDestinationId) { saveState = true }
                            launchSingleTop = true
                            restoreState = true
                        }
                    } else {
                        navController.navigate(item.route) {
                            // Avoid duplicate routes on back stack.
                            popUpTo(navController.graph.startDestinationId) { saveState = true }
                            launchSingleTop = true
                        }
                    }
                },
                icon = {
                    Icon(
                        imageVector = item.icon(isSelected),
                        contentDescription = item.label
                    )
                },
                label = {
                    Text(
                        text = item.label,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis
                    )
                },
                alwaysShowLabel = true
            )
        }
    }
}

// ------------------------------------------------------------------
// Placeholder destination composables
// ------------------------------------------------------------------

/** Diagnosis Home screen. */
@Composable
private fun DiagnoseHomeNav(onItemClicked: (String) -> Unit = {}) {
    // Diagnosis home is now handled directly in the NavHost via DiagnosisStartScreen
}

/** Parts Search screen. */
@Composable
private fun PartsSearchNav(onItemClicked: (String) -> Unit = {}) {
    PartsSearchContent(onItemClicked = onItemClicked)
}

/** My Cars screen. */
@Composable
private fun MyCarsNav() {
    MyCarsContent()
}

/** Tech Cards screen. */
@Composable
private fun TechCardsContent() {
    Column(
        modifier = Modifier.padding(16.dp),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        Text(
            text = "Tech Cards",
            style = MaterialTheme.typography.headlineMedium
        )
    }
}

/** Profile screen. */
@Composable
private fun ProfileContent() {
    Column(
        modifier = Modifier.padding(16.dp),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        Text(
            text = "Profile",
            style = MaterialTheme.typography.headlineMedium
        )
    }
}

/** Diagnosis result for a specific [id] (deep link target). */
@Composable
private fun DiagnosisResultNav(id: String) {
    // In production: fetch diagnosis by ID and show result
    // For now, show a simple placeholder
    androidx.compose.foundation.layout.Column(
        modifier = Modifier.padding(16.dp),
        horizontalAlignment = androidx.compose.foundation.layout.Alignment.CenterHorizontally
    ) {
        androidx.compose.material3.Text(
            text = "Результат диагностики: $id",
            style = MaterialTheme.typography.headlineMedium
        )
    }
}

/** Diagnosis detail for a specific [id] (deep link target). */
@Composable
private fun DiagnosisDetailNav(id: String) {
    Text("Diagnosis detail: $id")
}

/** Parts detail for a specific [id] (deep link target). */
@Composable
private fun PartsDetailNav(id: String) {
    Text("Parts detail: $id")
}

/** Placeholder diagnosis home content. */
@Composable
private fun DiagnoseHomeContent(onItemClicked: (String) -> Unit = {}) {
    Column(
        modifier = Modifier.padding(16.dp),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        Text(
            text = "Diagnosis Home",
            style = MaterialTheme.typography.headlineMedium
        )
        Spacer(modifier = Modifier.height(8.dp))
        Text(
            text = "Tap to open a diagnosis detail (deep link simulation)",
            style = MaterialTheme.typography.bodyMedium,
            color = MaterialTheme.colorScheme.primary
        )
    }
}

/** Placeholder parts search content. */
@Composable
private fun PartsSearchContent(onItemClicked: (String) -> Unit = {}) {
    Column(
        modifier = Modifier.padding(16.dp),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        Text(
            text = "Parts Search",
            style = MaterialTheme.typography.headlineMedium
        )
        Spacer(modifier = Modifier.height(8.dp))
        Text(
            text = "Tap to open a parts detail (deep link simulation)",
            style = MaterialTheme.typography.bodyMedium,
            color = MaterialTheme.colorScheme.primary
        )
    }
}

/** Placeholder my cars content. */
@Composable
private fun MyCarsContent() {
    androidx.compose.foundation.layout.Column(
        modifier = Modifier.padding(16.dp),
        horizontalAlignment = androidx.compose.foundation.layout.Alignment.CenterHorizontally
    ) {
        androidx.compose.material3.Text(
            text = "My Cars",
            style = MaterialTheme.typography.headlineMedium
        )
    }
}

/** Placeholder tech cards content. */
@Composable
private fun TechCardsContent() {
    androidx.compose.foundation.layout.Column(
        modifier = Modifier.padding(16.dp),
        horizontalAlignment = androidx.compose.foundation.layout.Alignment.CenterHorizontally
    ) {
        androidx.compose.material3.Text(
            text = "Tech Cards",
            style = MaterialTheme.typography.headlineMedium
        )
    }
}

/** Placeholder profile content. */
@Composable
private fun ProfileContent() {
    androidx.compose.foundation.layout.Column(
        modifier = Modifier.padding(16.dp),
        horizontalAlignment = androidx.compose.foundation.layout.Alignment.CenterHorizontally
    ) {
        androidx.compose.material3.Text(
            text = "Profile",
            style = MaterialTheme.typography.headlineMedium
        )
    }
}
