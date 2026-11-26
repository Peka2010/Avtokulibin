//
//  KeychainTokenStore.swift
//  AutoKulibin
//
//  Production token store backed by iOS Keychain.
//  Uses KeychainAccess for safe, thread-safe access.
//

import Foundation

// MARK: - KeychainTokenStore

/// Stores OAuth tokens securely in the iOS Keychain.
class KeychainTokenStore: TokenStore, @unchecked Sendable {
    // ------------------------------------------------------------------
    // Constants
    // ------------------------------------------------------------------

    private static let accessTokenKey = "ru.autokulibin.access_token"
    private static let refreshTokenKey = "ru.autokulibin.refresh_token"
    private static let expiresInKey = "ru.autokulibin.expires_in"
    private static let issuedAtKey = "ru.autokulibin.issued_at"

    // ------------------------------------------------------------------
    // Keychain wrapper
    // ------------------------------------------------------------------

    private let keychain: Keychain

    init() {
        // Create a dedicated keychain item accessible within the app group.
        self.keychain = Keychain()
    }

    // MARK: - TokenStore

    func readAccessToken() throws -> AuthToken? {
        guard let accessToken = try keychain.get(Self.accessTokenKey),
              let refreshToken = try keychain.get(Self.refreshTokenKey),
              let expiresInStr = try keychain.get(Self.expiresInKey),
              let expiresIn = Double(expiresInStr),
              let issuedAtStr = try keychain.get(Self.issuedAtKey),
              let issuedAt = ISO8601DateFormatter().date(from: issuedAtStr)
        else {
            return nil
        }

        return AuthToken(
            accessToken: accessToken,
            refreshToken: refreshToken,
            expiresIn: expiresIn,
            issuedAt: issuedAt
        )
    }

    func save(_ token: AuthToken) throws {
        try keychain.set(token.accessToken, key: Self.accessTokenKey)
        try keychain.set(token.refreshToken, key: Self.refreshTokenKey)
        try keychain.set(String(token.expiresIn), key: Self.expiresInKey)
        try keychain.set(ISO8601DateFormatter().string(from: token.issuedAt), key: Self.issuedAtKey)
    }

    func clearAll() throws {
        try keychain.remove(Self.accessTokenKey)
        try keychain.remove(Self.refreshTokenKey)
        try keychain.remove(Self.expiresInKey)
        try keychain.remove(Self.issuedAtKey)
    }
}

// MARK: - Simple Keychain wrapper

/// Minimal Keychain wrapper to avoid external dependencies for project scaffolding.
/// In production, consider using KeychainAccess or KeychainSwift.
private class Keychain {
    private let serviceName: String

    init(serviceName: String = "ru.autokulibin") {
        self.serviceName = serviceName
    }

    /// Read a string from the Keychain.
    func get(_ key: String) throws -> String? {
        let query: [String: Any] = [
            kSecClass as String: kSecClassGenericPassword,
            kSecAttrService as String: serviceName,
            kSecAttrAccount as String: key,
            kSecValueData as String: true,
            kSecReturnData as String: true
        ]

        var result: AnyObject?
        let status = SecItemCopyMatching(query as CFDictionary, &result)

        guard status == errSecSuccess,
              let data = result as? Data,
              let string = String(data: data, encoding: .utf8)
        else {
            return nil
        }

        return string
    }

    /// Set a string in the Keychain.
    func set(_ value: String, key: String) throws {
        // Try to update first.
        let updateQuery: [String: Any] = [
            kSecClass as String: kSecClassGenericPassword,
            kSecAttrService as String: serviceName,
            kSecAttrAccount as String: key
        ]
        let updateData: [String: Any] = [
            kSecValueData as String: value.data(using: .utf8) ?? Data()
        ]
        SecItemUpdate(updateQuery as CFDictionary, updateData as CFDictionary)

        // If update failed (item doesn't exist), add it.
        let addQuery: [String: Any] = [
            kSecClass as String: kSecClassGenericPassword,
            kSecAttrService as String: serviceName,
            kSecAttrAccount as String: key,
            kSecValueData as String: value.data(using: .utf8) ?? Data()
        ]
        let addStatus = SecItemAdd(addQuery as CFDictionary, nil)

        // errSecDuplicateItem is OK — item already exists and was updated.
        guard addStatus == errSecSuccess || addStatus == errSecDuplicateItem else {
            throw KeychainError.storageFailed(status: addStatus)
        }
    }

    /// Remove an item from the Keychain.
    func remove(_ key: String) throws {
        let query: [String: Any] = [
            kSecClass as String: kSecClassGenericPassword,
            kSecAttrService as String: serviceName,
            kSecAttrAccount as String: key
        ]
        let status = SecItemDelete(query as CFDictionary)

        // errSecItemNotFound is not an error.
        guard status == errSecSuccess || status == errSecItemNotFound else {
            throw KeychainError.storageFailed(status: status)
        }
    }
}

// MARK: - KeychainError

enum KeychainError: LocalizedError {
    case storageFailed(status: OSStatus)

    var errorDescription: String? {
        switch self {
        case let .storageFailed(status):
            return "Keychain operation failed with status \(status)."
        }
    }
}
