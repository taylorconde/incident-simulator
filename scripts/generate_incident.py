"""
Gerador de incidentes aleatórios — simula o fluxo de alertas
que chegam num ambiente de produção real (CloudWatch, Datadog, etc.)
"""

import uuid
import random
from datetime import datetime


SERVICES = [
    "api-gateway-prod",
    "lambda-checkout",
    "lambda-auth",
    "step-functions-billing",
    "dynamo-orders",
    "dynamo-users",
    "s3-assets",
    "cloudfront-cdn",
]

TEMPLATES = {
    "CRITICAL": [
        "Timeout em cascata nas Lambdas de {service}",
        "DynamoDB throttling severo em {service} — writes rejeitados",
        "Lambda de {service} em loop infinito — custo explosivo",
        "API Gateway retornando 502 para 100% das requisições de {service}",
    ],
    "HIGH": [
        "State machine travada no step principal de {service}",
        "Latência p99 de {service} acima de 5000ms",
        "Erros 503 em {service} — instâncias não respondem",
        "Step Functions execution failures > 40% em {service}",
    ],
    "MEDIUM": [
        "Aumento de erros 4xx em {service} nas últimas 2h",
        "Consumo de memória da Lambda {service} acima de 80%",
        "Dead Letter Queue de {service} acumulando mensagens",
        "Latência de leitura no DynamoDB de {service} acima do normal",
    ],
    "LOW": [
        "Lentidão pontual em queries de relatório de {service}",
        "Log de {service} reportando warnings de conexão intermitente",
        "Uso de storage de {service} acima de 70%",
        "Certificado SSL de {service} expira em 30 dias",
    ],
}


def generate_incident(severity: str = None) -> dict:
    """
    Gera um incidente aleatório.
    Se severity não for passada, sorteia com peso — CRITICAL é raro.
    """
    if severity is None:
        severity = random.choices(
            ["LOW", "MEDIUM", "HIGH", "CRITICAL"],
            weights=[40, 35, 20, 5],
            k=1
        )[0]

    service = random.choice(SERVICES)
    description = random.choice(TEMPLATES[severity]).format(service=service)

    return {
        "incident_id": f"INC-{uuid.uuid4().hex[:6].upper()}",
        "severity":    severity,
        "service":     service,
        "description": description,
        "source":      "cloudwatch-alarm",
        "generated_at": datetime.utcnow().isoformat(),
    }


def generate_batch(n: int = 5) -> list[dict]:
    return [generate_incident() for _ in range(n)]


if __name__ == "__main__":
    print("🔔 Simulando fila de alertas de produção...\n")
    batch = generate_batch(8)
    for inc in batch:
        print(f"  [{inc['severity']:8}] {inc['incident_id']}  {inc['service']}")
        print(f"           {inc['description']}\n")