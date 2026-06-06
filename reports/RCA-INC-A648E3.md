# RCA — INC-A648E3

> Documento gerado automaticamente pelo Incident Response Simulator.

---

## 1. Resumo Executivo

| Campo          | Valor |
|----------------|-------|
| **ID**         | INC-A648E3 |
| **Serviço**    | `dynamo-users` |
| **Severidade** | HIGH |
| **Status**     | IN_PROGRESS |
| **Detectado**  | 2026-06-06T17:04:15.369122 |
| **Fechado**    | 2026-06-06T17:04:15.369244 |
| **TTR**        | 0s |

---

## 2. Descrição do Incidente

Latência p99 de dynamo-users acima de 5000ms

---

## 3. Impacto

Médio-alto — degradação parcial, SLA em risco.

---

## 4. Linha do Tempo

| Timestamp | Evento |
|-----------|--------|
| `2026-06-06T17:04:15.369122` | Incidente detectado pelo CloudWatch |
| `2026-06-06T17:04:15.369166` | Evento recebido pela Lambda de triagem |
| `2026-06-06T17:04:15.369244` | Incidente encerrado |

---

## 5. Resposta Aplicada

**Ação:** `on-call engineer paged`

on-call engineer paged

---

## 6. Causa Raiz (Hipótese)

> ⚠️ Em ambiente real, esta seção é preenchida pelo time após investigação.
> Sugestão de investigação para `dynamo-users`:

- Verificar CloudWatch Logs nas janelas de `2026-06-06T17:04:15.369122` ± 15 min
- Analisar métricas de throttling, timeout e error rate no X-Ray
- Revisar últimos deploys via CI/CD anteriores ao incidente
- Checar DLQ (Dead Letter Queue) associada ao serviço

---

## 7. Ações Corretivas

- [ ] Revisar limites de concorrência da Lambda `dynamo-users`
- [ ] Adicionar alarme de antecipação (p95 latency threshold)
- [ ] Documentar runbook específico para este padrão de falha
- [ ] Revisar política de retry e backoff exponencial

---

## 8. Lições Aprendidas

- Incidentes de severidade `HIGH` em `dynamo-users` requerem atenção ao padrão de escalada
- TTR de **0s** — avaliar se está dentro do SLA contratado
- Considerar automação adicional para reduzir intervenção manual

---

*Gerado em: 2026-06-06T17:04:15.369468 UTC*
