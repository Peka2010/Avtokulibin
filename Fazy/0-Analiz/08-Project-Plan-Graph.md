@startuml Автокулибин-Проектный-Граф
' ============================================================
' Проект АвтоКулибин — Граф плана (Mock-First v2)
' Дата: 2026-09-28
' ============================================================

skinparam monochrome false
skinparam packageStyle rectangle
skinparam defaultFontName "Helvetica"
skinparam backgroundColor #FAFAFA
skinparam shadowing false
skinparam roundcorner 10
skinparam padding 8

left to right direction

' ═══════════════════════════════════════════════════════════
' FAZE 0 — ANALYSIS
' ═══════════════════════════════════════════════════════════

package "📋 ФАЗА 0: АНАЛИЗ (PM)" #e3f2fd {
  [0.1 Анализ БТ/СТ] as BRD
  [0.2 Epic → 45 US] as EPIC
  [0.3 RICE Приоритизация] as PRI
  [0.4 Sprint Plan] as PLAN
  [0.5 Risk Register] as RISK
  [0.6 Resource Plan] as RES
  
  BRD --> EPIC
  EPIC --> PRI
  PRI --> PLAN
  PLAN --> RISK
  PLAN --> RES
  
  note bottom of PLAN
    7 спринтов
    ~82 задачи
    445 SP
  end note
}

' ═══════════════════════════════════════════════════════════
' GATE 0
' ═══════════════════════════════════════════════════════════

rectangle "✅ QG-0<br/>PASS" as QG0 {
  [Sprint Backlog]
  [45 US с AC]
  [Roadmap]
}

PLAN --> QG0

' ═══════════════════════════════════════════════════════════
' FAZE 1 — DESIGN
' ═══════════════════════════════════════════════════════════

package "🎨 ФАЗА 1: ПРОЕКТИРОВАНИЕ" #fce4ec {
  
  package "🏗 Architect" #fff3e0 {
    [API Contract<br/>OpenAPI 3.0] as API
    [Data Model<br/>PostgreSQL] as DATA
    [State Machines] as STATE
  }
  
  package "🔒 Security" #ffebee {
    [STRIDE Threat Model] as THREAT
    [152-ФЗ Compliance] as COMPLIANCE
    [Auth Design JWT/SMS] as AUTHDES
  }
  
  package "🎨 Designer" #e8f5e9 {
    [User Flows] as UFLOW
    [Wireframes] as WIREFRAME
    [Hi-Fi Screens<br/>+ Design Tokens] as HIRES
    [WCAG 2.1 AA] as A11Y
  }
  
  API --> DATA
  API --> THREAT
  UFLOW --> WIREFRAME
  WIREFRAME --> HIRES
  HIRES --> A11Y
}

QG0 --> API
QG0 --> THREAT
QG0 --> UFLOW

' ═══════════════════════════════════════════════════════════
' GATE 1
' ═══════════════════════════════════════════════════════════

rectangle "✅ QG-1<br/>PASS" as QG1 {
  [OpenAPI valid]
  [0 crit vulns]
  [All MVP screens]
}

API --> QG1
THREAT --> QG1
HIRES --> QG1

' ═══════════════════════════════════════════════════════════
' FAZE 2 — IMPLEMENTATION (Sprint 0-5)
' ═══════════════════════════════════════════════════════════

rectangle "⚙️ ФАЗА 2: РЕАЛИЗАЦИЯ" #fff8e1 {
  
  ' DevOps track
  package "🔧 DevOps" #e8f5e9 {
    [S0: K8s + CI/CD] as S0_DO
    [S0: Monitoring] as S0_MON
    [S6: Prod Deploy] as S6_DO
  }
  
  ' Backend track
  package "⚙️ Backend" #fff3e0 {
    [S0: FastAPI<br/>Schema] as S0_BE
    [S1: User CRUD<br/>Auth API] as S1_BE
    [S2: Diagnosis API] as S2_BE
    [S3: Parts +<br/>TechCard API] as S3_BE
    [S4: KB +<br/>History API] as S4_BE
    [S5: Billing +<br/>OAuth] as S5_BE
  }
  
  ' DB track
  package "🗄 DB" #f3e5f5 {
    [S0: Schema<br/>Migrations] as S0_DB
    [S1: Car Catalog] as S1_DB
    [S2: pgvector<br/>KB Seed] as S2_DB
  }
  
  ' iOS track
  package "🍎 iOS" #e8eaf6 {
    [S1: Registration<br/>Add Vehicle] as S1_IOS
    [S2: Diagnosis Chat<br/>History] as S2_IOS
    [S3: Parts Search<br/>Analogs UI] as S3_IOS
    [S4: Offline<br/>Core Data] as S4_IOS
    [S5: Payment UI<br/>Apple ID] as S5_IOS
  }
  
  ' Android track
  package "🤖 Android" #e0f2f1 {
    [S1: Registration<br/>Add Vehicle] as S1_AND
    [S2: Diagnosis Chat<br/>History] as S2_AND
    [S3: Parts Search<br/>Analogs UI] as S3_AND
    [S4: Offline<br/>Room DB] as S4_AND
    [S5: Payment UI<br/>Google OAuth] as S5_AND
  }
  
  ' QA track
  package "🧪 QA" #fce4ec {
    [S1: Auth Tests] as S1_QA
    [S2: Diagnosis Tests] as S2_QA
    [S3: Parts+Tests] as S3_QA
    [S4: Perf+RAG] as S4_QA
    [S6: Regression] as S6_QA
  }
  
  ' AI track
  package "🤖 AI" #f3e5f5 {
    [S2: Eval Framework] as S2_AI
    [S3: AntiInjection] as S3_AI
    [S4: KB Classification] as S4_AI
    [S5: KB Scale 500+] as S5_AI
  }
}

' Dependencies
QG1 --> S0_DO
QG1 --> S0_DB
QG1 --> S0_BE
QG1 --> S1_IOS
QG1 --> S1_AND

' Sprint dependencies
S0_DO --> S0_DB
S0_DB --> S0_BE
S0_BE --> S1_BE
S1_BE --> S2_BE
S2_BE --> S3_BE
S3_BE --> S4_BE
S4_BE --> S5_BE

S0_DB --> S1_DB
S1_DB --> S2_DB

S1_BE --> S1_IOS
S1_BE --> S1_AND
S1_DB --> S1_IOS
S1_DB --> S1_AND

S2_BE --> S2_IOS
S2_BE --> S2_AND
S2_DB --> S2_IOS
S2_DB --> S2_AND

S3_BE --> S3_IOS
S3_BE --> S3_AND

S4_BE --> S4_IOS
S4_BE --> S4_AND

S5_BE --> S5_IOS
S5_BE --> S5_AND

' AI dependencies
S1_BE --> S2_AI
S2_AI --> S3_AI
S3_AI --> S4_AI
S4_AI --> S5_AI

' QA dependencies
S1_QA --> S2_QA
S2_QA --> S3_QA
S3_QA --> S4_QA
S4_QA --> S6_QA

' ═══════════════════════════════════════════════════════════
' Sprint 6 — Release + GigaChat
' ═══════════════════════════════════════════════════════════

rectangle "🚀 Sprint 6<br/>Release + GigaChat" #c8e6c9 {
  [S6: GigaChat<br/>Connection] as S6_GC
  [S6: Real vs<br/>Mock Eval] as S6_EVAL
  [S6: BusTester] as S6_BT
  [S6: Security<br/>Pen-Test] as S6_SEC
  [S6: App Store<br/>Prep] as S6_STORE
}

S5_DO --> S6_DO
S5_BE --> S6_GC
S5_AI --> S6_GC
S5_QA --> S6_QA

S6_DO --> QG2
S6_GC --> QG2
S6_EVAL --> QG2
S6_QA --> QG2
S6_BT --> QG2
S6_SEC --> QG2
S6_STORE --> QG2

' ═══════════════════════════════════════════════════════════
' FINAL GATE
' ═══════════════════════════════════════════════════════════

rectangle "🏁 FINAL GATE" #4caf50 {
  [All QG Passed]
  [0 Critical Bugs]
  [152-ФЗ OK]
  [GigaChat Validated]
  [BusTester OK]
} as FINAL

QG2 --> FINAL

' ═══════════════════════════════════════════════════════════
' MVP RELEASE
' ═══════════════════════════════════════════════════════════

rectangle "🚀 MVP RELEASE" #2e7d32 {
  [App Store]
  [Google Play]
  [Production K8s]
  [GigaChat Live]
} as RELEASE

FINAL --> RELEASE

' ═══════════════════════════════════════════════════════════
' POST-MVP
' ═══════════════════════════════════════════════════════════

rectangle "🔮 POST-MVP<br/>(Q2 2027+)" #90a4ae {
  [Community Agent]
  [Video Agent]
  [Voice Agent]
  [Shop Integration]
  [Advanced Analytics]
} as POSTMVP

RELEASE --> POSTMVP

note top right of S2_AI
  🆕 NEW v2
  Eval framework
  для валидации
  real vs mock
end note

note top right of S6_GC
  🆕 NEW v2
  Подключение
  GigaChat
  только теперь
end note

note bottom of QG0
  Sprint 0: 12 задач
  ~120K руб/мес
  Mock-first
end note

@enduml
