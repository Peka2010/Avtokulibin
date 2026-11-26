/*
 * CollectionsScreen.kt
 *
 * MS-11: Collections — Create + List collections (Android/Compose).
 * Stub implementation — collections not yet backed by backend API.
 */
package ru.autokulibin.screens.parts

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.Dialog
import ru.autokulibin.core.designsystem.*

/**
 * Collections screen.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun CollectionsScreen(
    modifier: Modifier = Modifier
) {
    var showCreateDialog by remember { mutableStateOf(false) }
    var newCollectionName by remember { mutableStateOf("") }

    // Mock collections (stub)
    var collections by remember {
        mutableStateOf(
            listOf(
                MockCollection("col-1", "Тормозная система", 5, "2025-01-15"),
                MockCollection("col-2", "Подвеска", 8, "2025-02-20"),
                MockCollection("col-3", "Фильтры", 3, "2025-03-10"),
            )
        )
    }

    Scaffold(
        modifier = modifier,
        topBar = {
            TopAppBar(
                title = { Text("Коллекции") },
                actions = {
                    IconButton(onClick = { showCreateDialog = true }) {
                        Icon(
                            imageVector = Icons.Default.Add,
                            contentDescription = "Новая коллекция"
                        )
                    }
                }
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .padding(padding)
                .fillMaxSize()
        ) {
            if (collections.isEmpty()) {
                EmptyState(
                    icon = Icons.Default.Folder,
                    title = "Коллекций пока нет",
                    subtitle = "Создайте коллекцию,\nчтобы группировать запчасти"
                )
            } else {
                LazyColumn(
                    contentPadding = PaddingValues(AKSpacing.md),
                    verticalArrangement = Arrangement.spacedBy(AKSpacing.sm)
                ) {
                    items(collections, key = { it.id }) { collection ->
                        CollectionRow(collection = collection)
                    }
                }
            }
        }
    }

    if (showCreateDialog) {
        Dialog(onDismissRequest = { showCreateDialog = false }) {
            Card(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(AKSpacing.lg),
                shape = RoundedCornerShape(16.dp)
            ) {
                Column(modifier = Modifier.padding(AKSpacing.lg), verticalArrangement = Arrangement.spacedBy(AKSpacing.lg)) {
                    Text(
                        text = "Новая коллекция",
                        style = AKTypography.HeadingSmall,
                        fontWeight = FontWeight.Semibold
                    )

                    OutlinedTextField(
                        value = newCollectionName,
                        onValueChange = { newCollectionName = it },
                        placeholder = { Text("Название коллекции") },
                        modifier = Modifier.fillMaxWidth()
                    )

                    Row(
                        horizontalArrangement = Arrangement.spacedBy(AKSpacing.md),
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        TextButton(onClick = { showCreateDialog = false }) {
                            Text("Отмена")
                        }
                        Button(
                            onClick = {
                                if (newCollectionName.isNotBlank()) {
                                    collections = listOf(
                                        MockCollection(
                                            "col-${System.currentTimeMillis()}",
                                            newCollectionName,
                                            0,
                                            java.time.LocalDate.now().toString()
                                        ),
                                        *collections.toTypedArray()
                                    )
                                    newCollectionName = ""
                                    showCreateDialog = false
                                }
                            },
                            enabled = newCollectionName.isNotBlank(),
                            modifier = Modifier.weight(1f)
                        ) {
                            Text("Создать")
                        }
                    }
                }
            }
        }
    }
}

// MARK: - Mock Collection

data class MockCollection(
    val id: String,
    val name: String,
    val partsCount: Int,
    val createdAt: String
)

// MARK: - Collection Row

@Composable
private fun CollectionRow(collection: MockCollection) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .clickable {},
        shape = RoundedCornerShape(12.dp),
        tonalElevation = 1.dp
    ) {
        Row(
            horizontalArrangement = Arrangement.spacedBy(AKSpacing.md),
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier.padding(AKSpacing.md)
        ) {
            Box(
                modifier = Modifier
                    .size(40.dp)
                    .background(Primary.copy(alpha = 0.12), RoundedCornerShape(8.dp)),
                contentAlignment = Alignment.Center
            ) {
                Icon(
                    imageVector = Icons.Default.Folder,
                    contentDescription = null,
                    tint = Primary,
                    modifier = Modifier.size(22.dp)
                )
            }

            Column(
                modifier = Modifier.weight(1f),
                verticalArrangement = Arrangement.spacedBy(2.dp),
                horizontalAlignment = Alignment.Start
            ) {
                Text(
                    text = collection.name,
                    style = AKTypography.BodyMedium,
                    fontWeight = FontWeight.Medium,
                    color = TextPrimary
                )
                Text(
                    text = "${collection.partsCount} запчастей",
                    style = AKTypography.Caption,
                    color = TextSecondary
                )
            }

            Icon(
                imageVector = Icons.Default.ChevronRight,
                contentDescription = null,
                tint = TextSecondary,
                modifier = Modifier.size(16.dp)
            )
        }
    }
}
