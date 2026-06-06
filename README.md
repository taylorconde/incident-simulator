# Incident Response Simulator

Simulador local de um pipeline de resposta a incidentes inspirado na stack
serverless da AWS — construído como projeto de estudo e portfólio.

## Motivação

Times de sustentação em cloud lidam diariamente com o ciclo:
**detectar → triar → responder → documentar**.
Na AWS, esse fluxo é orquestrado por Lambda, Step Functions e DynamoDB.
Este projeto simula esse ciclo localmente, sem dependência de conta AWS.

## Arquitetura

```
Alerta (CloudWatch simulado)
        │
        ▼
┌───────────────────┐
│  StateMachine     │  ← simula Step Functions
│                   │
│  DetectIncident   │  valida e enriquece o evento
│       │           │
│  TriageIncident   │  invoca a Lambda de triagem
│       │           │
│   ChoiceState     │  roteia por severidade
│  ┌────┴────┐      │
│  │         │      │
│ AUTO   WAR_ROOM   │  ... e outros estados
│  RESOLVE   │      │
│       │    │      │
│  CloseIncident    │
└───────────────────┘
        │
        ▼
DynamoMock (dict em memória)
        │
        ▼
incidents/*.json  +  reports/RCA-*.md
```

## Stack simulada

| Componente AWS     | Equivalente local              |
|--------------------|-------------------------------|
| Lambda             | `simulator/lambda_handler.py` |
| Step Functions     | `simulator/step_functions.py` |
| DynamoDB           | `simulator/dynamo_mock.py`    |
| CloudWatch Alarms  | `scripts/generate_incident.py`|
| Runbook / KB       | `reports/RCA-*.md`            |

## Estrutura do projeto

```
incident-simulator/
├── simulator/
│   ├── lambda_handler.py      # Lambda: triagem de incidentes
│   ├── step_functions.py      # State Machine: orquestração do fluxo
│   ├── dynamo_mock.py         # Mock de DynamoDB
│   └── incident_workflow.py   # Fluxo alternativo (sem Step Functions)
├── scripts/
│   ├── generate_incident.py   # Gerador de alertas aleatórios
│   └── rca_report.py          # Gerador de RCA em Markdown
├── incidents/                 # JSONs dos incidentes processados
├── reports/                   # Relatórios RCA gerados
└── run.py                     # Entrypoint principal
```

## Como executar

```bash
# Sem dependências externas — Python 3.10+ padrão
python3 run.py
```

**Output esperado:**
- Pipeline de execução no terminal por incidente
- JSONs salvos em `incidents/`
- RCAs em Markdown salvos em `reports/` (apenas HIGH e CRITICAL)

## Fluxo de severidade

| Severidade | Ação             | RCA gerado |
|------------|------------------|------------|
| LOW        | AUTO_RESOLVE     | ❌         |
| MEDIUM     | NOTIFY_TEAM      | ❌         |
| HIGH       | PAGE_ON_CALL     | ✅         |
| CRITICAL   | WAR_ROOM         | ✅         |

## Conceitos demonstrados

- **Serverless pattern**: event-driven, stateless handlers, orquestração por estado
- **Incident lifecycle**: detecção → triagem → roteamento → encerramento → RCA
- **Choice State**: roteamento condicional por severidade (equivalente ao ASL)
- **Persistência**: mock de DynamoDB + arquivos JSON como fonte de verdade
- **Documentação operacional**: geração automática de RCA com TTR e ações corretivas