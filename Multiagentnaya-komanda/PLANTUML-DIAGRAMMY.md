# PlantUML диаграммы мультиагентной команды «АвтоКулибин»

---

## 1. Диаграмма компонентов — Внутренняя команда разработки

```plantuml
@startuml АвтоКулибин_Команда_Компоненты

skinparam componentStyle rectangle
skinparam backgroundColor #FAFAFA
skinparam monochrome true

title Компоненты мультиагентной команды разработки «АвтоКулибин»

package "Оркестрация" #LightBlue {
  [Pipeline Manager] as PMM
  [Dependency Resolver] as DR
  [Quality Gate] as QG
}

package "Агенты команды" #LightGreen {
  [PM-Agent] as PMA
  [Architect-Agent] as AA
  [Security-Agent] as SA
  [Designer-Agent] as DA
  [Backend-Agent] as BA
  [Frontend-iOS-Agent] as FIA
  [Frontend-Android-Agent] as FAA
  [DB-Agent] as DBA
  [QA-Agent] as QA
  [AI-Agent] as AIA
  [DevOps-Agent] as DOA
  [BusTester-Agent] as BTA
}

package "Внешние системы" #LightYellow {
  [SberTrack] as ST
  [GigaChat API] as GCA
  [Confluence] as CON
  [GitHub] as GH
}

PMM --> PMA : распределяет задачи
PMM --> AA : передаёт требования
PMM --> QA : запрашивает отчёты

AA --> BA : передаёт API-контракт
AA --> DBA : передаёт data model
AA --> AIA : передаёт AI-требования

SA --> AA : проверяет архитектуру
SA --> BA : проверяет API
SA --> DOA : проверяinfra

BA --> GCA : вызывает GigaChat
BA --> ST : синхронизирует статусы
BA --> CON : публикует документацию

FIA --> BA : вызывает API
FAA --> BA : вызывает API

QA --> BA : тестирует API
QA --> FIA : тестирует UI
QA --> FAA : тестирует UI

AIA --> GCA : управляет промптами
AIA --> ST : создаёт задачи

DOA --> GH : управляет CI/CD
DOA --> ST : разворачивает окружения

BTA --> BA : проверяет бизнес-логику
BTA --> ST : проверяет требования

legend right
  Зелёные — агенты разработки
  Синие — оркестрация
  Жёлтые — внешние системы
endlegend

@enduml
```

---

## 2. Sequence Diagram — Pipeline спринта

```plantuml
@startuml АвтоКулибин_Sprint_Pipeline

actor "Человек (Владелец)" as Human
participant "PM-Agent" as PMA
participant "Architect-Agent" as AA
participant "Security-Agent" as SA
participant "AI-Agent" as AIA
participant "Backend-Agent" as BA
participant "QA-Agent" as QA

== Фаза 0: Анализ ==

Human -> PMA : Эпик + Дедлайн
PMA -> PMA : Декомпозиция эпика
PMA -> AA : Передача требований
AA -> AA : Проектирование API-контракта
AA -> SA : Запрос проверки безопасности
SA -> SA : Аудит архитектуры
SA --> AA : Одобрено / На доработку
AA --> PMA : API-контракт готов

== Фаза 1: Разработка ==

PMA -> BA : Передача задач из бэклога
BA -> AIA : Запрос промпта для AI-агента
AIA -> AIA : Проектирование промпта
AIA --> BA : Промпт готов
BA -> BA : Реализация API

== Фаза 2: Тестирование ==

PMA -> QA : Запуск тестирования
QA -> QA : Системное тестирование API
QA -> QA : UI-тестирование (iOS/Android)
QA --> PMA : Результат тестирования

alt Тесты пройдены
  PMA --> Human : Отчёт: все тесты пройдены
else Тесты не пройдены
  PMA -> BA : Возврат на доработку
  note right: Цикл повторяется
end

== Фаза 3: Релиз ==

PMA --> Human : Спринт завершён
note over Human,QA
  Статус синхронизируется с SberTrack
  (проект DTSNSSUM)
end note

@enduml
```

---

## 3. Sequence Diagram — Продуктовый мультиагент (диагностика)

```plantuml
@startuml АвтоКулибин_Продукт_Диагностика

actor "Пользователь" as User
participant "Agent-Diagnostician" as Diag
participant "Agent-LibsManager" as Libs
participant "Agent-PartsExpert" as Parts
participant "Agent-TechCard" as TechCard
participant "Agent-Billing" as Billing

User -> Diag : "Шумит двигатель при торможении"

alt Пользователь с ЛК
  Diag -> Diag : Проверка контекста (ЛК, авто, история)
else Пользователь без ЛК
  Diag -> Billing : Запрос на оплату диагностики
  Billing --> Diag : Оплата подтверждена
end

Diag -> Libs : Поиск по "шум при торможении"
Libs --> Diag : "Колодки, диски, подшипники"

Diag -> User : "Уточните: шум постоянный или только при сильном торможении?"
User -> Diag : "При сильном торможении, слева"

Diag -> Diag : Диагностика (уверенность 0.8)
Diag -> Parts : "Подобрать колодки для [Марка/Модель/Год], слева"
Parts -> Libs : "Каталог запчастей [Марка/Модель/Год]"
Libs --> Parts : "Оригинал: XXX, Аналог1: YYY, Аналог2: ZZZ"
Parts --> Diag : "Список запчастей с ценами"

Diag --> User : "Диагноз: износ колодок слева. Варианты: [список]"

User -> Diag : "Сформируйте техкарту"
Diag -> TechCard : "Сгенерировать техкарту [диагноз + запчасти]"
TechCard -> Libs : "Шаблон техкарты [тормозная система]"
Libs --> TechCard : "Шаблоны и спецификации"
TechCard --> Diag : "DOCX-файл техкарты"
Diag --> User : "Техкарта готова, ссылка для скачивания"

@enduml
```

---

## 4. State Machine — Жизненный цикл задачи

```plantuml
@startuml АвтоКулибин_Статусы_Задач

(*) --> "Новая" as New

"Новая" --> "В работе" : PM назначил исполнителя
"В работе" --> "На ревью" : Исполнитель завершил работу
"В работе" --> "Новая" : Блокер (обратная связь)

"На ревью" --> "В работе" : Rework (не одобрено)
"На ревью" --> "Протестировано" : Одобрено архитектором

"Протестировано" --> "Готово" : QA passed
"Протестировано" --> "В работе" : QA failed (баг)

"Готово" --> (*) : Задача завершена

legend right
  Синие — агенты
  Зелёные — качество
  Красные — блокеры
endlegend

note right of "В работе"
  Агенты: Backend, Frontend, AI
end note

note left of "На ревью"
  Агенты: Architect, Security
end note

note right of "Протестировано"
  Агенты: QA, BusTester
end note

@enduml
```

---

## 5. Activity Diagram — Качество и Quality Gate

```plantuml
@startuml АвтоКулибин_Quality_Gate

start

:Задача завершена агентом-исполнителем;

:Результат попадает в Quality Gate;

if (Выход не null?) then (no)
  :Grade: FAILED
  --> "Вернуть на доработку";
else (yes)
  if (Длина > 10 символов?) then (no)
    :Grade: NEEDS_REVISION
    --> "Вернуть на доработку";
  else (yes)
    if (Архитектор одобрил API-контракт?) then (no)
      :Grade: NEEDS_REVISION
      --> "Вернуть на доработку";
    else (yes)
      if (Безопасность проверена?) then (no)
        :Grade: NEEDS_REVISION
        --> "Вернуть на доработку";
      else (yes)
        if (QA passed?) then (no)
          :Grade: NEEDS_REVISION
          --> "Вернуть на доработку";
        else (yes)
          :Grade: EXCELLENT / GOOD
          --> "Передать следующему агенту";
        endif
      endif
    endif
  endif
endif

"Вернуть на доработку" --> :Агент исправляет результат;
"Передать следующему агенту" --> (*)

end
@enduml
```

---

## 6. Deployment Diagram

```plantuml
@startuml АвтоКулибин_Deployment

skinparam node {
  BackgroundColor LightBlue
  BorderColor DarkBlue
}

cloud "Kubernetes Cluster" #LightGreen {
  
  package "Микросервисы разработки" {
    [Pipeline Manager] as PMM
    [PM-Agent]
    [Architect-Agent]
    [AI-Agent]
    [Backend-Agent]
    [QA-Agent]
  }
  
  package "Микросервисы продукта" {
    [Diagnotician] as Diag
    [Parts-Expert] as Parts
    [TechCard-Generator] as TechCard
    [Libs-Manager] as Libs
    [Billing-Agent] as Billing
  }
  
  package "Базы данных" {
    [PostgreSQL] as PG
    [Vector DB] as VDB
    [SberTrack MCP] as ST
  }
}

cloud "Внешние сервисы" #LightYellow {
  [GigaChat API] as GCA
  [Платёжные сервисы] as PS
  [GitHub] as GH
}

PMM --> GH : CI/CD
PMM --> ST : синхронизация

PM --> Architect-Agent
PM --> AI-Agent

Architect-Agent --> Backend-Agent : API-контракт

Diag --> Libs : запросы к базе
Parts --> Libs : каталог запчастей
TechCard --> Libs : шаблоны техкарт

Billing --> PS : обработка платежей

MMS --> GCA : вызовы GigaChat
Diagnotician --> GCA : вызовы GigaChat

PG --> PMM : хранение задач
PG --> Diagnotician : хранение сессий
VDB --> Libs : векторная память

@enduml
```

---

## 7. Использование диаграмм

### Для генерации изображений:

1. **Онлайн:** https://www.plantuml.com/plantuml/ — вставить код и получить PNG/SVG
2. **VS Code:** расширение "PlantUML" — preview прямо в редакторе
3. **Командная строка:** `plantuml diagram.puml`

### Рекомендации:

| Диаграмма | Когда использовать |
|---|---|
| Компоненты | Презентация архитектуры команде |
| Pipeline спринта | Объяснение процесса разработки |
| Продуктовая диагностика | Презентация продукта стейкхолдерам |
| State Machine | Документация для разработчиков |
| Quality Gate | Обучение QA-процессам |
| Deployment | Инфраструктура и DevOps |
