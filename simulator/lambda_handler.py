"""
Simula o comportamento de uma AWS Lambda function.
Na AWS real, o runtime chama handler(event, context) automaticamente.
Aqui fazemos isso manualmente para fins de simulação.
"""

import json
import uuid
from datetime import datetime


class LambdaContext:
    """Simula o objeto 'context' que a AWS injeta em toda Lambda."""
    def __init__(self, function_name: str):
        self.function_name = function_name
        self.aws_request_id = str(uuid.uuid4())
        self.invoked_at = datetime.utcnow().isoformat()

    def __repr__(self):
        return f"<LambdaContext fn={self.function_name} req={self.aws_request_id}>"


def handler(event: dict, context: LambdaContext) -> dict:
    """
    Entry point da Lambda — equivalente ao que você registra no console AWS.

    event: dict com os dados do incidente (vem do API Gateway, SNS, etc.)
    context: metadados da execução (injetado pelo runtime da AWS)
    """
    print(f"[Lambda] Invocado: {context.function_name} | request_id={context.aws_request_id}")

    # Valida campos obrigatórios no evento
    required_fields = ["incident_id", "severity", "service", "description"]
    missing = [f for f in required_fields if f not in event]
    if missing:
        return _response(400, {"error": f"Campos obrigatórios ausentes: {missing}"})

    severity = event["severity"].upper()
    if severity not in ("LOW", "MEDIUM", "HIGH", "CRITICAL"):
        return _response(400, {"error": f"Severity inválida: {severity}"})

    # Monta o payload enriquecido que segue para o próximo step
    enriched = {
        **event,
        "severity": severity,
        "received_at": datetime.utcnow().isoformat(),
        "request_id": context.aws_request_id,
        "status": "TRIAGED",
    }

    print(f"[Lambda] Incidente triado: {json.dumps(enriched, indent=2)}")
    return _response(200, enriched)


def _response(status_code: int, body: dict) -> dict:
    """Formato padrão de resposta do API Gateway + Lambda."""
    return {
        "statusCode": status_code,
        "body": body,
    }


def invoke(event: dict, function_name: str = "incident-triage-fn") -> dict:
    """
    Simula a chamada boto3.client('lambda').invoke(...)
    Na AWS seria: lambda_client.invoke(FunctionName=..., Payload=...)
    """
    context = LambdaContext(function_name)
    return handler(event, context)