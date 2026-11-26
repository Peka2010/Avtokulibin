//
//  CollectionsView.swift
//  AutoKulibin
//
//  MS-11: Collections — Create + List collections.
//  Stub implementation — collections not yet backed by backend API.
//

import SwiftUI

// MARK: - CollectionsView

struct CollectionsView: View {
    @StateObject private var viewModel = PartsViewModel(apiClient: .shared)
    @State private var showCreateSheet = false
    @State private var newCollectionName = ""
    @Environment(\.dismiss) private var dismiss

    // Mock collections (stub until backend implemented)
    @State private var collections: [MockCollection] = [
        MockCollection(id: "col-1", name: "Тормозная система", partsCount: 5, createdAt: "2025-01-15T00:00:00Z"),
        MockCollection(id: "col-2", name: "Подвеска", partsCount: 8, createdAt: "2025-02-20T00:00:00Z"),
        MockCollection(id: "col-3", name: "Фильтры", partsCount: 3, createdAt: "2025-03-10T00:00:00Z"),
    ]

    var body: some View {
        NavigationView {
            VStack(spacing: 0) {
                if collections.isEmpty {
                    EmptyStateView(
                        icon: "square.and.folder",
                        title: "Коллекций пока нет",
                        subtitle: "Создайте коллекцию,\nчтобы группировать запчасти"
                    )
                } else {
                    List {
                        ForEach(collections) { collection in
                            CollectionRow(collection: collection) {
                                // Navigate to collection detail (stub)
                            }
                        }
                        .onDelete(perform: deleteCollections)
                    }
                    .listStyle(.plain)
                }
            }
            .navigationTitle("Коллекции")
            .toolbar {
                ToolbarItem(placement: .primaryAction) {
                    Button(action: { showCreateSheet = true }) {
                        Image(systemName: "plus")
                            .foregroundColor(.akPrimary)
                    }
                }
            }
            .sheet(isPresented: $showCreateSheet) {
                NavigationView {
                    VStack(spacing: AKSpacing.lg) {
                        TextField("Название коллекции", text: $newCollectionName)
                            .textFieldStyle(.roundedBorder)

                        Button(action: createCollection) {
                            Text("Создать")
                                .font(.akBodyMedium)
                                .fontWeight(.semibold)
                                .foregroundColor(.white)
                                .frame(maxWidth: .infinity)
                                .padding(.vertical, AKSpacing.md)
                                .background(Color.akPrimary)
                                .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))
                        }

                        if let error = viewModel.collectionCreateError {
                            Text(error)
                                .font(.akBodySmall)
                                .foregroundColor(.akDanger)
                        }
                    }
                    .padding(.lg)
                    .navigationTitle("Новая коллекция")
                    .toolbar {
                        ToolbarItem(placement: .cancellationAction) {
                            Button("Отмена") { dismiss() }
                        }
                    }
                }
            }
        }
    }

    // MARK: - Actions

    private func createCollection() {
        guard !newCollectionName.trimmingCharacters(in: .whitespaces).isEmpty else { return }
        viewModel.createCollection(name: newCollectionName)
        // Stub: add mock collection locally
        let newCollection = MockCollection(
            id: "col-\(UUID().uuidString.prefix(8))",
            name: newCollectionName,
            partsCount: 0,
            createdAt: ISO8601DateFormatter().string(from: Date())
        )
        collections.insert(newCollection, at: 0)
        newCollectionName = ""
        showCreateSheet = false
    }

    private func deleteCollections(at offsets: IndexSet) {
        collections.remove(atOffsets: offsets)
    }
}

// MARK: - Mock Collection

struct MockCollection: Identifiable, Equatable {
    let id: String
    let name: String
    let partsCount: Int
    let createdAt: String
}

// MARK: - Collection Row

struct CollectionRow: View {
    let collection: MockCollection
    let onTap: () -> Void

    var body: some View {
        Button(action: onTap) {
            HStack(spacing: AKSpacing.md) {
                Image(systemName: "square.and.folder")
                    .font(.system(size: 22))
                    .foregroundColor(.akPrimary)
                    .frame(width: 40, height: 40)
                    .background(Color.akPrimaryLight)
                    .clipShape(RoundedRectangle(cornerRadius: AKRadius.md))

                VStack(alignment: .leading, spacing: AKSpacing.xs) {
                    Text(collection.name)
                        .font(.akBodyMedium)
                        .foregroundColor(.akTextPrimary)

                    Text("\(collection.partsCount) запчастей")
                        .font(.akCaption)
                        .foregroundColor(.akTextSecondary)
                }

                Spacer()

                Image(systemName: "chevron.right")
                    .font(.akCaption)
                    .foregroundColor(.akTextSecondary)
            }
            .padding(.vertical, AKSpacing.sm)
        }
        .buttonStyle(.plain)
    }
}

// MARK: - Preview

#Preview {
    CollectionsView()
}
