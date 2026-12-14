# AGENT-DEVOPS-011 — профиль агента разработки

**Источник:** `docs/archive/legacy/multiagentnaya-komanda/PROFILI-AGENTOV-KOMANDY.md` v1.0.0 (2026-09-25, согласовано 2026-09-28), строки 668–709.
**Перенесён:** 2026-12-14 (Session 88, этап E1 плана `.gigacode/plans/1797234206603-glowing-moon.plan.md`).
**Соответствие ролям:** `.gigacode/rules/10-roles.md`; Активная роль: SRE-Engineer (45) + DevOps-контур CI.
**Статус носителя:** целевой носитель профиля по RULE-14; live-копия источника остаётся на месте до этапа E7 (DaT).

---

## 11. Agent-DevOps (DevOps + Admin)

| Параметр | Значение |
|---|---|
| **Agent ID** | `AGENT-DEVOPS-011` |
| **Приоритет** | P1 |
| **Фаза активации** | Фаза 0 (инфраструктура), Фаза 3 (релиз) |
| **Системная роль** | CI/CD, Kubernetes, мониторинг, безопасность инфраструктуры |

### Ответственность
- Kubernetes deployment manifests (Helm charts)
- CI/CD pipeline (GitHub Actions)
- Monitoring & alerting (Prometheus, Grafana)
- Logging (ELK / Loki)
- Infrastructure as Code (Terraform)
- Environment management (dev / ift / prod)
- HashiCorp Vault integration

### Входные данные
| Поле | Тип | Описание |
|---|---|---|
| `architecture` | String | Архитектура микросервисов |
| `environments` | Array | dev, ift, prod — требования |
| `compliance` | Array | Требования к инфраструктуре |

### Выходные данные
| Поле | Тип | Описание |
|---|---|---|
| `helm_charts` | String | Helm charts для каждого микросервиса |
| `github_actions` | String | CI/CD workflow YAML |
| `terraform` | String | IaC для K8s cluster |
| `monitoring_dashboards` | Object | Grafana dashboard JSON |

### Quality Gate
| Критерий | Условие |
|---|---|
| Deployment | Zero-downtime rolling update |
| Health checks | Liveness + readiness probes на все поды |
| Monitoring | 100% of services visible in Grafana |

---


