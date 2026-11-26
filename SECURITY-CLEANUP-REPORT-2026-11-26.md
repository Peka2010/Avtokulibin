# ОТЧЁТ ОБ УДАЛЕНИИ НЕСАНКЦИОНИРОВАННОГО ПО

## 1. Сведения о инциденте

| Поле | Значение |
|------|----------|
| **Дата обнаружения** | 25.11.2026 15:16 МСК |
| **Хост** | cab-wsm-0090631 |
| **Источник обнаружения** | Система мониторинга кибербезопасности |
| **Пользователь** | 16699948 |
| **Дата устранения** | 26.11.2026 |
| **Статус** | ✅ УСТРАНЁНО |

---

## 2. Выявленная активность

Системой мониторинга зафиксирован пакет команд, выполненных 25.11.2026:

```
curl --proto=https --tlsv1.2 -fsSL -o /dev/null -w %{url_effective} \
  https://github.com/cloud-ru/evo-cmcp/releases/latest

curl --proto=https --tlsv1.2 -fsSL -o /var/folders/.../checksums.txt \
  https://github.com/cloud-ru/evo-cmcp/releases/download/v1.9.0/checksums.txt

curl --proto=https --tlsv1.2 -fsSL -o /var/folders/.../evo_1.9.0_darwin_amd64.tar.gz \
  https://github.com/cloud-ru/evo-cmcp/releases/download/v1.9.0/evo_1.9.0_darwin_amd64.tar.gz

curl -fsSL https://raw.githubusercontent.com/cloud-ru/evo-cmcp/main/install.sh | sh
```

**Описание ПО:** `cloud-ru/evo-cmcp` — панель управления конфигурациями (Configuration Management Control Panel) от провайдера Cloud.ru, версия 1.9.0.

---

## 3. Выполненные действия по устранению

### ЭТАП 1 — Инвентаризация (26.11.2026, до удаления)

| Элемент | Статус | Расположение |
|---------|:------:|--------------|
| Бинарный файл evo | ✅ Найден | `/Users/16699948/.local/bin/evo` (21 228 096 байт, Mach-O 64-bit x86_64) |
| Временные файлы (checksums, tar.gz) | ✅ Уже удалены | macOS автоматически очистила `/tmp` и `/var/folders` |
| Демоны / LaunchAgents | ✅ Не обнаружены |launchctl не нашла задач `evo` или `cloud-ru` |
| Конфигурационные файлы | ✅ Не обнаружены | Отсутствуют в `~/.config/`, `~/Library/Preferences/`, `~/Library/Caches/` |

### ЭТАП 2 — Удаление

| Действие | Команда | Результат |
|----------|---------|:---------:|
| Удаление бинарного файла | `rm -f /Users/16699948/.local/bin/evo` | ✅ Подтверждено |

### ЭТАП 3 — Верификация

| Проверка | Результат |
|----------|:---------:|
| `ls -la /Users/16699948/.local/bin/evo` | ❌ No such file or directory |
| `which evo` | ❌ Не найден в PATH |
| `find /var/folders -name "tmp.ArgshRYzRL"` | ✅ Пусто |
| `find /tmp -name "*evo*"` | ✅ Пусто |
| `launchctl list \| grep -i evo` | ✅ Пусто |

---

## 4. Итоговый статус

| Элемент | Статус |
|---------|:------:|
| Бинарный файл удалён | ✅ ДА |
| Временные файлы отсутствуют | ✅ ДА |
| Демоны/службы отсутствуют | ✅ ДА |
| ПО полностью деинсталлировано | ✅ ДА |

**Несанкционированное ПО (`cloud-ru/evo-cmcp` v1.9.0) полностью удалено с хоста `cab-wsm-0090631`. Инцидент закрыт.**

---

*Отчёт сформирован 26.11.2026 автоматически в ответ на предписание Службы кибербезопасности.*
