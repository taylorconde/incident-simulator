"""
Gera relatório de Root Cause Analysis (RCA) em Markdown.

Na prática de sustentação, o RCA é o documento que fecha o ciclo de um
incidente: o que aconteceu, por que aconteceu, e o que vai mudar.
Aqui geramos automaticamente com base nos dados do incidente processado.
"""

import json
from datetime import datetime
from pathlib import Path

REPORTS_DIR = Path("reports")
INCIDENTS_DIR = Path("incidents")

# Apenas incidentes dessas severidades geram RCA formal
RCA_THRESHOLD = {"HIGH", "CRITICAL"}

IMPACT_MAP = {
    "CRITICAL": "Alto — degradação total do serviço, impacto direto em usuários finais.",
    "HIGH":     "Médio-alto — degradação parcial, SLA em risco.",
    "MEDIUM":   "Médio — impacto limitado, sem violação de SLA imediata.",
    "LOW":      "Baixo — impacto mínimo, sem efeito perceptível ao usuário final.",
}

ACTION_LABELS = {
    "WAR_ROOM":     "Ponte de crise aberta — todos os times convocados.",
    "PAGE_ON_CALL": "Engenheiro de plantão acionado via PagerDuty.",
    "NOTIFY_TEAM":  "Time notificado via canal #incidents.",
    "AUTO_RESOLVE": "Resolução automática aplicada — sem intervenção humana.",
}


def save_incident(incident: dict):
    """Persiste o incidente como JSON em /incidents."""
    INCIDENTS_DIR.mkdir(exist_ok=True)
    path = INCIDENTS_DIR / f"{incident['incident_id']}.json"
    path.write_text(json.dumps(incident, indent=2, ensure_ascii=False))
    print(f"[RCA] Incidente salvo: {path}")


def generate_rca(incident: dict) -> str | None:
    """
    Gera o relatório RCA em Markdown.
    Retorna None se o incidente não atingir o threshold de severidade.
    """
    severity = incident.get("severity", "LOW")

    if severity not in RCA_THRESHOLD:
        print(f"[RCA] {incident['incident_id']} — severidade {severity} abaixo do threshold, RCA não gerado.")
        return None

    REPORTS_DIR.mkdir(exist_ok=True)

    incident_id  = incident["incident_id"]
    service      = incident.get("service", "unknown")
    description  = incident.get("description", "")
    detected_at  = incident.get("detected_at", "N/A")
    received_at  = incident.get("received_at", "N/A")
    closed_at    = incident.get("closed_at", "N/A")
    next_action  = incident.get("next_action") or incident.get("resolution", "N/A")
    status       = incident.get("status", "UNKNOWN")
    impact       = IMPACT_MAP.get(severity, "Desconhecido")
    action_label = ACTION_LABELS.get(next_action, next_action)

    # Calcula TTR (Time to Resolve) se tiver os dois timestamps
    ttr = _calc_ttr(detected_at, closed_at)

    report = f"""# RCA — {incident_id}

> Documento gerado automaticamente pelo Incident Response Simulator.

---

## 1. Resumo Executivo

| Campo          | Valor |
|----------------|-------|
| **ID**         | {incident_id} |
| **Serviço**    | `{service}` |
| **Severidade** | {severity} |
| **Status**     | {status} |
| **Detectado**  | {detected_at} |
| **Fechado**    | {closed_at} |
| **TTR**        | {ttr} |

---

## 2. Descrição do Incidente

{description}

---

## 3. Impacto

{impact}

---

## 4. Linha do Tempo

| Timestamp | Evento |
|-----------|--------|
| `{detected_at}` | Incidente detectado pelo CloudWatch |
| `{received_at}` | Evento recebido pela Lambda de triagem |
| `{closed_at}` | Incidente encerrado |

---

## 5. Resposta Aplicada

**Ação:** `{next_action}`

{action_label}

---

## 6. Causa Raiz (Hipótese)

> ⚠️ Em ambiente real, esta seção é preenchida pelo time após investigação.
> Sugestão de investigação para `{service}`:

- Verificar CloudWatch Logs nas janelas de `{detected_at}` ± 15 min
- Analisar métricas de throttling, timeout e error rate no X-Ray
- Revisar últimos deploys via CI/CD anteriores ao incidente
- Checar DLQ (Dead Letter Queue) associada ao serviço

---

## 7. Ações Corretivas

- [ ] Revisar limites de concorrência da Lambda `{service}`
- [ ] Adicionar alarme de antecipação (p95 latency threshold)
- [ ] Documentar runbook específico para este padrão de falha
- [ ] Revisar política de retry e backoff exponencial

---

## 8. Lições Aprendidas

- Incidentes de severidade `{severity}` em `{service}` requerem atenção ao padrão de escalada
- TTR de **{ttr}** — avaliar se está dentro do SLA contratado
- Considerar automação adicional para reduzir intervenção manual

---

*Gerado em: {datetime.utcnow().isoformat()} UTC*
"""

    path = REPORTS_DIR / f"RCA-{incident_id}.md"
    path.write_text(report, encoding="utf-8")
    print(f"[RCA] Relatório gerado: {path}")
    return report


def _calc_ttr(detected_at: str, closed_at: str) -> str:
    """Calcula o Time to Resolve entre dois timestamps ISO."""
    try:
        start = datetime.fromisoformat(detected_at)
        end   = datetime.fromisoformat(closed_at)
        delta = end - start
        seconds = int(delta.total_seconds())
        if seconds < 60:
            return f"{seconds}s"
        elif seconds < 3600:
            return f"{seconds // 60}min {seconds % 60}s"
        else:
            return f"{seconds // 3600}h {(seconds % 3600) // 60}min"
    except Exception:
        return "N/A"