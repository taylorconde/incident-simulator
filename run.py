from simulator.step_functions import StateMachine
from scripts.generate_incident import generate_batch, generate_incident
from scripts.rca_report import save_incident, generate_rca

machine = StateMachine("incident-response-workflow")

# Garante ao menos um incidente crítico no batch para ver o RCA
incidents = generate_batch(4) + [
    generate_incident("CRITICAL"),
    generate_incident("HIGH"),
]

print("🔔 Processando incidentes...\n")

for raw in incidents:
    result = machine.execute(raw)
    out    = result["output"]

    # Persiste JSON do incidente
    save_incident(out)

    # Gera RCA se HIGH ou CRITICAL
    generate_rca(out)

    incident_id = out.get("incident_id", "???")
    status      = out.get("status", "UNKNOWN")
    resolution  = out.get("resolution", "-")
    print(f"  ✅ {incident_id} | {out.get('severity')} | {status} | {resolution}\n")