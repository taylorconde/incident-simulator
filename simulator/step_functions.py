"""
Simula uma AWS Step Functions State Machine.

Na AWS, uma State Machine é definida em Amazon States Language (JSON).
Aqui representamos cada estado como um método Python — mesma lógica,
sem a infraestrutura.

Fluxo real de uma State Machine de incident response:
  DetectIncident → TriageIncident → [Choice] → NotifyTeam / AutoResolve / PageOnCall / WarRoom → CloseIncident
"""

from datetime import datetime
from simulator.lambda_handler import invoke as lambda_invoke


class StateMachine:
    def __init__(self, name: str):
        self.name = name
        self.history: list[dict] = []  # equivalente ao execution history da AWS

    def execute(self, input_event: dict) -> dict:
        """
        Inicia a execução da state machine.
        Na AWS: sfn_client.start_execution(stateMachineArn=..., input=...)
        """
        execution_id = f"{self.name}-{datetime.utcnow().strftime('%Y%m%dT%H%M%S%f')}"
        print(f"\n[StepFunctions] Execução iniciada: {execution_id}")

        self._log("DetectIncident", "ENTERED", input_event)
        state = self._state_detect(input_event)

        self._log("TriageIncident", "ENTERED", state)
        state = self._state_triage(state)

        if state.get("statusCode") != 200:
            self._log("TriageIncident", "FAILED", state)
            return self._finish(execution_id, "FAILED", state)

        incident = state["body"]

        # Choice State — equivale ao "Type": "Choice" no ASL
        next_state_name = self._choice_route(incident["severity"])
        self._log("ChoiceState", "EVALUATED", {"next": next_state_name})

        state_handlers = {
            "AutoResolve": self._state_auto_resolve,
            "NotifyTeam":  self._state_notify_team,
            "PageOnCall":  self._state_page_on_call,
            "WarRoom":     self._state_war_room,
        }

        handler = state_handlers[next_state_name]
        self._log(next_state_name, "ENTERED", incident)
        incident = handler(incident)

        self._log("CloseIncident", "ENTERED", incident)
        incident = self._state_close(incident)

        return self._finish(execution_id, "SUCCEEDED", incident)

    # ------------------------------------------------------------------ #
    #  States                                                              #
    # ------------------------------------------------------------------ #

    def _state_detect(self, event: dict) -> dict:
        """Task State: valida e enriquece o evento bruto."""
        print(f"  → [DetectIncident] service={event.get('service')} severity={event.get('severity')}")
        return {**event, "detected_at": datetime.utcnow().isoformat()}

    def _state_triage(self, event: dict) -> dict:
        """Task State: delega para a Lambda de triagem."""
        print(f"  → [TriageIncident] invocando Lambda...")
        return lambda_invoke(event)

    def _state_auto_resolve(self, incident: dict) -> dict:
        print(f"  → [AutoResolve] incidente resolvido automaticamente.")
        return {**incident, "status": "RESOLVED", "resolution": "auto-remediation applied"}

    def _state_notify_team(self, incident: dict) -> dict:
        print(f"  → [NotifyTeam] notificando canal #incidents no Slack.")
        return {**incident, "status": "IN_PROGRESS", "resolution": "team notified via Slack"}

    def _state_page_on_call(self, incident: dict) -> dict:
        print(f"  → [PageOnCall] acionando engenheiro de plantão via PagerDuty.")
        return {**incident, "status": "IN_PROGRESS", "resolution": "on-call engineer paged"}

    def _state_war_room(self, incident: dict) -> dict:
        print(f"  → [WarRoom] 🚨 abrindo ponte de crise — todos os times convocados.")
        return {**incident, "status": "IN_PROGRESS", "resolution": "war room opened"}

    def _state_close(self, incident: dict) -> dict:
        """Task State final — registra encerramento."""
        incident["closed_at"] = datetime.utcnow().isoformat()
        print(f"  → [CloseIncident] status={incident['status']}")
        return incident

    # ------------------------------------------------------------------ #
    #  Internals                                                           #
    # ------------------------------------------------------------------ #

    def _choice_route(self, severity: str) -> str:
        """
        Choice State — equivale a regras de condição no Amazon States Language.
        Ex: {"Variable": "$.severity", "StringEquals": "CRITICAL", "Next": "WarRoom"}
        """
        return {
            "LOW":      "AutoResolve",
            "MEDIUM":   "NotifyTeam",
            "HIGH":     "PageOnCall",
            "CRITICAL": "WarRoom",
        }.get(severity, "NotifyTeam")

    def _log(self, state: str, event_type: str, data: dict):
        entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "state": state,
            "type": event_type,
        }
        self.history.append(entry)

    def _finish(self, execution_id: str, status: str, output: dict) -> dict:
        print(f"[StepFunctions] Execução {status}: {execution_id}\n")
        return {
            "execution_id": execution_id,
            "status": status,
            "output": output,
            "history": self.history,
        }