//
//  NavigationRoutes.swift
//  AutoKulibin
//
//  Centralised navigation routes and deep-link parsing for the entire app.
//  Both the tab bar and deep-link handlers reference this enum to stay
//  in sync.
//

import Foundation

// MARK: - NavigationRoute

/// The set of deep-linkable routes recognised by the app.
///
/// Each associated value carries the parameters needed to drive the
/// destination view (typically a resource `id`).
enum NavigationRoute: Equatable, Sendable {
    /// Open the diagnosis detail for `id`.
    case diagnosis(id: String)

    /// Open the parts detail for `id`.
    case parts(id: String)

    /// Open the tech card for `id`.
    case techCard(id: String)

    /// Open the Add Car screen.
    case addCar

    /// Open the Collections screen.
    case collections

    // MARK: - Parsing

    /// Parses a ``URL`` into a ``NavigationRoute``, or returns `nil` if
    /// the URL does not match any known scheme.
    ///
    /// Supported URL schemes:
    /// - `autokulibin://diagnosis/{id}`
    /// - `autokulibin://parts/{id}`
    /// - `autokulibin://techcard/{id}`
    /// - `https://autokulibin.com/diagnosis/{id}` (Universal Links)
    /// - `https://autokulibin.com/parts/{id}`
    /// - `https://autokulibin.com/techcard/{id}`
    static func from(url: URL) -> NavigationRoute? {
        // 1. Custom URL scheme: autokulibin://host/id
        if let host = url.host, !host.isEmpty {
            let segments = url.path
                .components(separatedBy: "/")
                .filter { !$0.isEmpty }
            if segments.count >= 2 {
                let type = segments[0]
                let id = segments[1]
                switch type {
                case "diagnosis": return .diagnosis(id: id)
                case "parts":     return .parts(id: id)
                case "techcard":  return .techCard(id: id)
                default:          return nil
                }
            }
            return nil
        }

        // 2. Universal Links / HTTPS: autokulibin.com/...
        guard let host = url.host?.lowercased(),
              host.hasSuffix("autokulibin.com") || host == "autokulibin.com"
        else { return nil }

        let segments = url.path
            .components(separatedBy: "/")
            .filter { !$0.isEmpty }

        guard segments.count >= 2 else { return nil }

        switch segments[0] {
        case "diagnosis":
            return .diagnosis(id: segments[1])
        case "parts":
            return .parts(id: segments[1])
        case "techcard":
            return .techCard(id: segments[1])
        default:
            return nil
        }
    }

    /// Builds an ``URL`` for a given route.
    var url: URL? {
        switch self {
        case let .diagnosis(id):
            URL(string: "autokulibin://diagnosis/\(id)")
        case let .parts(id):
            URL(string: "autokulibin://parts/\(id)")
        case let .techCard(id):
            URL(string: "autokulibin://techcard/\(id)")
        }
    }
}

// MARK: - Tab routes

/// Routes that correspond to the five bottom tabs.
enum TabRoute: String, CaseIterable, Sendable {
    case diagnosis   = "diagnosis"
    case parts       = "parts"
    case cars        = "cars"
    case techCards   = "tech-cards"
    case profile     = "profile"
}
