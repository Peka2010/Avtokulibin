//
//  AutoKulibinApp.swift
//  AutoKulibin
//
//  Main entry point. Manages authentication state transitions and
//  deep-link routing. Uses NavigationStack + TabView with 5 tabs.
//

import SwiftUI

// MARK: - AuthState

/// Top-level authentication state machine.
enum AuthState: Equatable, Sendable {
    /// No session — show the login flow.
    case loggedOut
    /// Session exists but we are verifying it — show an onboarding / loading screen.
    case checking
    /// Valid session — show the main tabbed navigation.
    case loggedIn
}

// MARK: - AutoKulibinApp

@main
struct AutoKulibinApp: App {
    // ------------------------------------------------------------------
    // State
    // ------------------------------------------------------------------

    @State private var authState: AuthState = .checking
    @State private var deepLink: URL?

    // ------------------------------------------------------------------
    // Lifecycle
    // ------------------------------------------------------------------

    init() {
        // Apply the global design system (colors, typography, etc.).
        applyGlobalAppearance()
    }

    var body: some Scene {
        WindowGroup {
            Group {
                switch authState {
                case .loggedOut:
                    LoginView {
                        // After successful login transition.
                        self.authState = .loggedIn
                    }

                case .checking:
                    OnboardingView {
                        // After onboarding / session check finishes.
                        self.authState = .loggedIn
                    }

                case .loggedIn:
                    MainTabView(deepLink: deepLink)
                }
            }
            .onAppear {
                // Verify session on launch.
                Task { await verifySession() }
            }
            // Deep-link handlers (Universal Links + custom URL scheme).
            .onContinueUserActivity(NSUserActivityTypeBrowsingWeb) { activity in
                handleActivity(activity)
            }
            .onOpenURL { url in
                deepLink = url
            }
        }
    }
}

// MARK: - Session verification

private extension AutoKulibinApp {
    /// Checks whether a valid session exists. If not, moves to `.loggedOut`.
    func verifySession() async {
        // In production, this checks keychain for tokens.
        // Placeholder: replace with actual auth check.
        do {
            let tokenStore: TokenStore = KeychainTokenStore()
            if let token = try tokenStore.readAccessToken(), !token.isExpired {
                authState = .loggedIn
            } else {
                authState = .loggedOut
            }
        } catch {
            authState = .loggedOut
        }
    }
}

// MARK: - Deep-link routing

private extension AutoKulibinApp {
    func handleActivity(_ activity: NSUserActivity) {
        guard activity.activityType == NSUserActivityTypeBrowsingWeb,
              let url = activity.webpageURL
        else { return }
        deepLink = url
    }
}

// MARK: - Placeholder views

/// Stub that is replaced by the actual login view during integration.
struct LoginView: View {
    let onLoginSuccess: () -> Void

    var body: some View {
        VStack(spacing: AKSpacing.md) {
            Text("AutoKulibin")
                .font(.akHeadingLarge)
                .foregroundColor(.akTextPrimary)

            Button("Sign In") {
                onLoginSuccess()
            }
            .buttonStyle(.akPrimary)
        }
        .padding()
    }
}

/// Stub that is replaced by the actual onboarding view.
struct OnboardingView: View {
    let onCompleted: () -> Void

    var body: some View {
        ProgressView("Verifying session…")
            .onAppear {
                // Simulate a session check delay.
                Task {
                    try? await Task.sleep(for: .seconds(1))
                    onCompleted()
                }
            }
    }
}

// MARK: - Global appearance

/// Applies the AutoKulibin design system at the app level.
private func applyGlobalAppearance() {
    // Default font across the app.
    UserDefaults.standard.register(defaults: [
        "AppleTextDirection": 0
    ])
}

// MARK: - Button style extension

extension View {
    /// Primary-button modifier using the AK design tokens.
    func buttonStyle(_ style: AKButtonStyle) -> some View {
        modifier(AKButtonStyleModifier(style: style))
    }
}

enum AKButtonStyle {
    case primary
}

struct AKButtonStyleModifier: ViewModifier {
    let style: AKButtonStyle

    func body(content: Content) -> some View {
        switch style {
        case .primary:
            content
                .buttonStyle(AKPrimaryButtonStyle())
        }
    }
}

struct AKPrimaryButtonStyle: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .foregroundColor(.white)
            .font(.akButtonText)
            .frame(maxWidth: .infinity)
            .padding(.vertical, AKSpacing.md)
            .background(Color.akPrimary)
            .cornerRadius(AKRadius.lg)
            .scaleEffect(configuration.isPressed ? 0.97 : 1.0)
            .animation(.easeInOut(duration: 0.15), value: configuration.isPressed)
    }
}
