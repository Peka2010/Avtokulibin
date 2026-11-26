//
//  MainTabView.swift
//  AutoKulibin
//
//  Main tabbed navigation with 5 bottom tabs.
//  Uses NavigationStack within each tab for deep push navigation.
//

import SwiftUI

// MARK: - MainTabView

/// Main tab view shown when the user is logged in.
struct MainTabView: View {
    // Deep link received from the OS.
    let deepLink: URL?

    @State private var selectedTab: Tab = .diagnosis
    // Navigation paths per tab (one per NavigationStack).
    @State private var diagnosisPath = NavigationPath()
    @State private var partsPath     = NavigationPath()
    @State private var carsPath      = NavigationPath()
    @State private var techCardsPath = NavigationPath()
    @State private var profilePath   = NavigationPath()

    // Auth state
    @State private var isLoggedIn = false

    var body: some View {
        Group {
            if isLoggedIn {
                tabbedContent
            } else {
                LoginView(onLoginSuccess: { isLoggedIn = true })
            }
        }
        .tint(.akPrimary)
        .onOpenURL { url in
            handleDeepLink(url)
        }
        .task {
            if let url = deepLink {
                handleDeepLink(url)
            }
        }
    }

    // MARK: - Tabbed content (authenticated)

    @ViewBuilder
    private var tabbedContent: some View {
        TabView(selection: $selectedTab) {
            // 0 — Diagnosis Home
            NavigationStack(path: $diagnosisPath) {
                DiagnosisStartView()
                    .navigationDestination(for: NavigationRoute.self) { route in
                        diagnosisDestination(for: route)
                    }
            }
            .tabItem {
                Label(Tab.diagnosis.title, systemImage: Tab.diagnosis.icon)
            }
            .tag(Tab.diagnosis)

            // 1 — Parts Search (MS-09)
            NavigationStack(path: $partsPath) {
                Parts.PartsSearchView(
                    onPartSelected: { partId in
                        partsPath.append(NavigationRoute.parts(id: partId))
                    },
                    onCollections: {
                        // Collections opens as a full-screen nav
                        partsPath.append(NavigationRoute.collections)
                    }
                )
                .navigationDestination(for: NavigationRoute.self) { route in
                    partsDestination(for: route)
                }
            }
            .tabItem {
                Label(Tab.parts.title, systemImage: Tab.parts.icon)
            }
            .tag(Tab.parts)

            // 2 — My Cars (real GarageListView)
            NavigationStack(path: $carsPath) {
                GarageListView(
                    onAddCar: { carsPath.append(NavigationRoute.addCar) },
                    onDiagnose: { carId in
                        // Navigate directly to diagnosis input with this car
                        diagnosisPath.append(NavigationRoute.diagnosisInput(carId: carId))
                    }
                )
            }
            .tabItem {
                Label(Tab.cars.title, systemImage: Tab.cars.icon)
            }
            .tag(Tab.cars)

            // 3 — Tech Cards (MS-12, MS-13)
            NavigationStack(path: $techCardsPath) {
                TechCards.TechCardListView()
                    .navigationDestination(for: NavigationRoute.self) { route in
                        techCardsDestination(for: route)
                    }
            }
            .tabItem {
                Label(Tab.techCards.title, systemImage: Tab.techCards.icon)
            }
            .tag(Tab.techCards)

            // 4 — Profile (MS-16)
            NavigationStack(path: $profilePath) {
                Profile.ProfileView(
                    onLogout: {
                        isLoggedIn = false
                    }
                )
            }
            .tabItem {
                Label(Tab.profile.title, systemImage: Tab.profile.icon)
            }
            .tag(Tab.profile)
        }
    }

    // MARK: - Navigation destinations

    @ViewBuilder
    private func diagnosisDestination(for route: NavigationRoute) -> some View {
        switch route {
        case .diagnosisInput(let carId):
            // Diagnosis input — user describes symptoms (car pre-selected from Garage)
            DiagnosisInputViewWithCar(carId: carId, useStreaming: true) { result in
                diagnosisPath.append(.diagnosis(id: result.id))
            }
        case .diagnosis(let id):
            DiagnosisResultView(result: sampleDiagnosisFromId(id))
        case .parts, .techCard, .collections:
            PlaceholderView("Parts / Tech Card detail")
        case .addCar:
            AddCarView(onSave: { _ = carsPath.removeLast() })
        }
    }

    @ViewBuilder
    private func partsDestination(for route: NavigationRoute) -> some View {
        switch route {
        case .parts(let id):
            Parts.PartsDetailView(partId: id) {
                _ = partsPath.removeLast()
            }
        case .collections:
            Parts.CollectionsView()
        case .diagnosis, .techCard:
            PlaceholderView("Diagnosis / Tech Card detail")
        case .addCar:
            AddCarView(onSave: { _ = carsPath.removeLast() })
        }
    }

    @ViewBuilder
    private func techCardsDestination(for route: NavigationRoute) -> some View {
        switch route {
        case .techCard(let id):
            TechCards.TechCardDetailView(techcardId: id) {
                _ = techCardsPath.removeLast()
            }
        case .diagnosis, .parts, .collections:
            PlaceholderView("Diagnosis / Parts detail")
        case .addCar:
            AddCarView(onSave: { _ = carsPath.removeLast() })
        }
    }

    // MARK: - Deep-link handling

    private func handleDeepLink(_ url: URL) {
        guard let route = NavigationRoute.from(url: url) else { return }

        let targetTab: Tab
        switch route {
        case .diagnosis: targetTab = .diagnosis
        case .parts:     targetTab = .parts
        case .techCard:  targetTab = .techCards
        case .collections: targetTab = .parts
        }
        selectedTab = targetTab

        switch route {
        case .diagnosis: diagnosisPath.append(route)
        case .parts:     partsPath.append(route)
        case .techCard:  techCardsPath.append(route)
        case .collections: partsPath.append(route)
        case .addCar:    carsPath.append(route)
        }
    }
}

// MARK: - Tab enumeration

enum Tab: Int, CaseIterable {
    case diagnosis
    case parts
    case cars
    case techCards
    case profile

    var title: String {
        switch self {
        case .diagnosis:   "Diagnosis"
        case .parts:       "Parts"
        case .cars:        "My Cars"
        case .techCards:   "Tech Cards"
        case .profile:     "Profile"
        }
    }

    var icon: String {
        switch self {
        case .diagnosis:   "magnifyingglass"
        case .parts:       "wrench.and.screwdriver"
        case .cars:        "car.rear"
        case .techCards:   "doc.text"
        case .profile:     "person.circle"
        }
    }
}

// MARK: - Placeholder views (stub screens — to be replaced in later sprints)

struct DiagnoseHomeView: View {
    var body: some View {
        VStack(spacing: AKSpacing.md) {
            Image(systemName: "magnifyingglass")
                .font(.system(size: 48))
                .foregroundColor(.akPrimary)
            Text("Diagnosis Home")
                .font(.akHeadingMedium)
                .foregroundColor(.akTextPrimary)
            Text("Select a car to start diagnosis")
                .font(.akBodySmall)
                .foregroundColor(.akTextSecondary)
        }
    }
}

struct PlaceholderView: View {
    let title: String
    var body: some View {
        VStack(spacing: AKSpacing.md) {
            Text(title)
                .font(.akHeadingMedium)
                .foregroundColor(.akTextPrimary)
            Text("Coming soon")
                .font(.akBodySmall)
                .foregroundColor(.akTextSecondary)
        }
    }
}

struct DiagnosisDetailView: View {
    let id: String
    var body: some View {
        VStack(spacing: AKSpacing.md) {
            Text("Diagnosis Detail")
                .font(.akHeadingMedium)
                .foregroundColor(.akTextPrimary)
            Text("ID: \(id)")
                .font(.akBodySmall)
                .foregroundColor(.akTextSecondary)
        }
    }
}

// MARK: - NavigationRoute extension for AddCar + DiagnosisInput + Collections

extension NavigationRoute {
    case addCar
    /// Diagnosis input with a pre-selected car ID.
    case diagnosisInput(carId: String)
    /// Collections screen
    case collections
}

// MARK: - Sample Diagnosis for Preview

private func sampleDiagnosisFromId(_ id: String) -> DiagnosisResult {
    DiagnosisResult(
        id: id,
        carId: "car-1",
        userId: "user-1",
        query: "Стучит подвеска на кочках, свистит ремень при запуске",
        causes: [
            DiagnosisCause(
                description: "Проверить амортизаторы и опорные подшипники",
                probability: 0.72,
                recommendedAction: "Заменить парами, проверить пыльники",
                partsCount: 4
            ),
            DiagnosisCause(
                description: "Проверить ремень генератора и натяжитель",
                probability: 0.59,
                recommendedAction: "Заменить при износе",
                partsCount: 2
            )
        ],
        confidence: 0.72,
        confidenceLevel: .medium,
        stcWarningMessage: "Низкая уверенность диагностики. Рекомендуем обратиться к специалисту.",
        isConfirmed: false,
        status: .complete,
        needsStc: true,
        partsNeeded: true,
        followUpQuestions: ["Заметили ли стук при повороте руля?"],
        suggestedPartsQuery: "амортизаторы Toyota Camry 2020",
        createdAt: ISO8601DateFormatter().string(from: Date())
    )
}

// MARK: - Preview

struct MainTabView_Previews: PreviewProvider {
    static var previews: some View {
        MainTabView(deepLink: nil)
    }
}
