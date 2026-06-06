"""
Orquestra o fluxo completo de um incidente:
  1. Receber evento bruto
  2. Invocar Lambda de triagem
  3. Persistir no DynamoDB mock
  4. Decidir próximo estado com base na severidade

Isso simula o que uma Step Functions State Machine faria na AWS.
"""

from simulator.lambda_handler import invoke as lambda_invoke
from simulator.dynamo_mock import DynamoMock
from datetime import datetime

# Instância global do "banco" — na AWS seria um DynamoDB real
db = DynamoMock()
db.create_table("incidents")


def process_incident(raw_event: dict) -> dict:
    """
    Fluxo principal. Recebe um evento bruto e conduz pelo pipeline.
    Retorna o estado final do incidente.
    """
    print("\n" + "=" * 50)
    print(f"[Workflow] Novo incidente recebido: {raw_event.get('incident_id', '???')}")

    # --- Step 1: Triagem via Lambda ---
    lambda_response = lambda_invoke(raw_event)

    if lambda_response["statusCode"] != 200:
        print(f"[Workflow] Falha na triagem: {lambda_response['body']}")
        return lambda_response

    incident = lambda_response["body"]

    # --- Step 2: Persistir no DynamoDB ---
    db.put_item(
        table_name="incidents",
        key=incident["incident_id"],
        item=incident,
    )
    print(f"[Workflow] Persistido no DynamoDB: {incident['incident_id']}")

    # --- Step 3: Roteamento por severidade (Choice State no Step Functions) ---
    next_action = _route_by_severity(incident["severity"])
    incident["next_action"] = next_action
    incident["resolved_at"] = datetime.utcnow().isoformat() if next_action == "AUTO_RESOLVE" else None

    # Atualiza registro com next_action
    db.put_item("incidents", incident["incident_id"], incident)

    print(f"[Workflow] Severidade={incident['severity']} → Ação={next_action}")
    print("=" * 50 + "\n")

    return incident


def _route_by_severity(severity: str) -> str:
    """
    Simula um Choice State do Step Functions.
    Na AWS, isso seria uma série de condições no JSON da state machine.
    """
    routing = {
        "LOW":      "AUTO_RESOLVE",
        "MEDIUM":   "NOTIFY_TEAM",
        "HIGH":     "PAGE_ON_CALL",
        "CRITICAL": "WAR_ROOM",          # aciona ponte de crise
    }
    return routing.get(severity, "UNKNOWN")


def get_all_incidents() -> list[dict]:
    return db.scan("incidents")