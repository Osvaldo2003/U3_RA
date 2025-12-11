# app/routers/diagnosis.py
from fastapi import APIRouter
from uuid import uuid4

from app.models import DiagnosisStart, DiagnosisMessage, DiagnosisSession
from app.core.datastructures import (
    diagnosis_sessions,
    undo_stack,
    urgency_levels,
    base_cost_range,
)

router = APIRouter()


@router.post("/start", response_model=DiagnosisSession)
def start_diagnosis(data: DiagnosisStart):
    session_id = str(uuid4())
    messages = [f"Usuario: {data.initial_symptom}"]

    if "freno" in data.initial_symptom.lower():
        category = "FRENOS"
        urgency = urgency_levels[1]  # AMARILLO
    else:
        category = "GENERAL"
        urgency = urgency_levels[0]  # VERDE

    session = {
        "id": session_id,
        "vehicle_id": data.vehicle_id,
        "messages": messages,
        "category": category,
        "urgency": urgency,
        "estimated_cost_range": base_cost_range,
    }

    diagnosis_sessions[session_id] = session
    undo_stack.append({"action": "start_session", "session_id": session_id})

    return session


@router.post("/{session_id}/message", response_model=DiagnosisSession | dict)
def add_message(session_id: str, data: DiagnosisMessage):
    session = diagnosis_sessions.get(session_id)
    if not session:
        return {"error": "Sesión no encontrada"}

    session["messages"].append(f"Usuario: {data.text}")
    undo_stack.append({"action": "add_message", "session_id": session_id})

    return session


@router.get("/{session_id}", response_model=DiagnosisSession | dict)
def get_session(session_id: str):
    session = diagnosis_sessions.get(session_id)
    if not session:
        return {"error": "Sesión no encontrada"}
    return session


@router.post("/undo")
def undo_last_action():
    from app.core.datastructures import undo_stack, diagnosis_sessions  # evitar ciclos

    if not undo_stack:
        return {"message": "Nada que deshacer"}

    last_action = undo_stack.pop()
    action = last_action["action"]
    session_id = last_action["session_id"]

    if action == "add_message":
        session = diagnosis_sessions.get(session_id)
        if session and session["messages"]:
            session["messages"].pop()
    elif action == "start_session":
        diagnosis_sessions.pop(session_id, None)

    return {"message": "Acción deshecha", "last_action": last_action}
