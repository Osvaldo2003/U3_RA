from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
from collections import deque
from uuid import uuid4
import unicodedata

# ==========================================
#   DEFINICIÓN GENERAL DE LA API
# ==========================================

app = FastAPI(
    title="AutoDiag - Estructuras de Datos",
    description=(
        "API de ejemplo para la materia de Estructuras de Datos.\n\n"
        "Demuestra:\n"
        "- 2 arreglos (urgency_levels, base_cost_range)\n"
        "- Listas (workshops_list, messages)\n"
        "- Pila (undo_stack)\n"
        "- Cola (appointments_queue)\n"
        "- Árbol (problem_tree)\n"
        "- Conjunto (global_specialties)\n"
        "- Diccionarios (vehicles, workshops, diagnosis_sessions)\n"
    ),
    version="1.0.0",
)

# ---------- CORS PARA FRONT (ej. 127.0.0.1:5500) ----------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # para demo permite todos los orígenes
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===========================
#   ESTRUCTURAS DE DATOS
# ===========================

# --- DICCIONARIOS ---
vehicles: Dict[str, dict] = {}            # id -> vehículo
workshops: Dict[str, dict] = {}           # id -> taller
diagnosis_sessions: Dict[str, dict] = {}  # id -> sesión diagnóstico

# --- LISTAS ---
workshops_list: List[dict] = []           # lista de talleres registrados
undo_stack: List[dict] = []               # PILA (LIFO) para deshacer acciones

# --- COLA (QUEUE) ---
appointments_queue: deque = deque()       # COLA (FIFO) para citas

# --- CONJUNTOS ---
global_specialties = set()                # conjunto de especialidades únicas

# --- ARREGLOS (2 mínimo) ---
urgency_levels = ["VERDE", "AMARILLO", "ROJO"]  # ARREGLO 1 (niveles fijos)
base_cost_range = [500, 1500]                  # ARREGLO 2 (costo min, max)


# ===========================
#   ÁRBOL DE PROBLEMAS
# ===========================

def normalize(text: str) -> str:
    """Normaliza texto eliminando acentos y pasando a minúsculas."""
    text = text.lower()
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return text


class ProblemNode:
    def __init__(self, name: str, children: Optional[List["ProblemNode"]] = None):
        self.name = name
        self.children = children or []

    def find_path(self, target: str, path: Optional[List[str]] = None) -> Optional[List[str]]:
        """
        Búsqueda en profundidad para encontrar un síntoma en el árbol.
        Estructura usada: ÁRBOL (ProblemNode con hijos).
        Se hace comparación normalizada (sin acentos, case-insensitive).
        """
        if path is None:
            path = []

        path.append(self.name)

        normalized_self = normalize(self.name)
        normalized_target = normalize(target)

        if normalized_self == normalized_target:
            return path

        for child in self.children:
            result = child.find_path(target, path.copy())
            if result:
                return result

        return None

    def to_dict(self) -> dict:
        """Convierte el árbol a un diccionario anidado para enviarlo al frontend."""
        return {
            "name": self.name,
            "children": [child.to_dict() for child in self.children]
        }


# Árbol fijo de ejemplo para problemas mecánicos
problem_tree = ProblemNode("Vehículo", children=[

    # --- MOTOR ---
    ProblemNode("Motor", children=[
        ProblemNode("No enciende"),
        ProblemNode("Se apaga en marcha"),
        ProblemNode("Sobrecalentamiento"),
        ProblemNode("Golpeteo en motor"),
        ProblemNode("Pérdida de potencia"),
    ]),

    # --- FRENOS ---
    ProblemNode("Frenos", children=[
        ProblemNode("Pedal esponjoso"),
        ProblemNode("Ruido al frenar"),
        ProblemNode("Vibración al frenar"),
        ProblemNode("Frenos muy duros"),
    ]),

    # --- SISTEMA ELÉCTRICO ---
    ProblemNode("Sistema eléctrico", children=[
        ProblemNode("Luces no encienden"),
        ProblemNode("Falla en tablero"),
        ProblemNode("Batería se descarga rápido"),
        ProblemNode("Alternador fallando"),
    ]),

    # --- TRANSMISIÓN ---
    ProblemNode("Transmisión", children=[
        ProblemNode("Golpe al cambiar velocidad"),
        ProblemNode("Patina la transmisión"),
        ProblemNode("Retardo al acelerar"),
        ProblemNode("Ruido en caja"),
    ]),

    # --- SUSPENSIÓN ---
    ProblemNode("Suspensión", children=[
        ProblemNode("Golpeteo en baches"),
        ProblemNode("Auto se inclina"),
        ProblemNode("Rebote excesivo"),
        ProblemNode("Dirección inestable"),
    ]),

    # --- SISTEMA DE COMBUSTIBLE ---
    ProblemNode("Combustible", children=[
        ProblemNode("Olor a gasolina"),
        ProblemNode("Fuga en línea de combustible"),
        ProblemNode("Motor falla al acelerar"),
        ProblemNode("Rendimiento bajo"),
    ]),
])


# ===========================
#   MODELOS (Pydantic)
# ===========================

class VehicleCreate(BaseModel):
    owner_name: str
    plate: str
    model: str


class WorkshopCreate(BaseModel):
    name: str
    city: str
    specialties: List[str]


class DiagnosisStart(BaseModel):
    vehicle_id: str
    initial_symptom: str


class DiagnosisMessage(BaseModel):
    text: str


class AppointmentCreate(BaseModel):
    vehicle_id: str
    workshop_id: str
    date: str
    time: str


# ===========================
#   ENDPOINTS
# ===========================

@app.get(
    "/",
    summary="Root – Mensaje inicial",
    tags=["Info"],
)
def root():
    """Mensaje simple para comprobar que la API está corriendo."""
    return {"message": "AutoDiag DS API funcionando"}


# -------- VEHÍCULOS (DICCIONARIO) --------

@app.post(
    "/vehicles",
    summary="Crear vehículo (usa diccionario)",
    tags=["Diccionario", "Vehículos"],
)
def create_vehicle(data: VehicleCreate):
    """
    Estructura de datos usada:
    - Diccionario global `vehicles` para guardar los vehículos mapeados por `id`.
    """
    vehicle_id = str(uuid4())
    vehicle = {
        "id": vehicle_id,
        "owner_name": data.owner_name,
        "plate": data.plate,
        "model": data.model,
    }
    vehicles[vehicle_id] = vehicle  # DICCIONARIO
    return vehicle


@app.get(
    "/vehicles/{vehicle_id}",
    summary="Obtener vehículo por ID (diccionario)",
    tags=["Diccionario", "Vehículos"],
)
def get_vehicle(vehicle_id: str):
    """Usa el diccionario `vehicles` con búsqueda por clave (id)."""
    vehicle = vehicles.get(vehicle_id)
    if not vehicle:
        return {"error": "Vehículo no encontrado"}
    return vehicle


# -------- TALLERES (LISTA + CONJUNTO + DICCIONARIO) --------

@app.post(
    "/workshops",
    summary="Crear taller (lista + conjunto + diccionario)",
    tags=["Lista", "Conjunto", "Diccionario", "Talleres"],
)
def create_workshop(data: WorkshopCreate):
    """
    Estructuras de datos usadas:
    - Diccionario `workshops` para mapear id -> taller.
    - Lista `workshops_list` para mantener el orden de registro.
    - Conjunto `global_specialties` para almacenar especialidades únicas.
    """
    workshop_id = str(uuid4())
    specialties_set = set(data.specialties)  # CONJUNTO

    workshop = {
        "id": workshop_id,
        "name": data.name,
        "city": data.city,
        "specialties": list(specialties_set),
    }

    workshops[workshop_id] = workshop      # DICCIONARIO
    workshops_list.append(workshop)        # LISTA
    global_specialties.update(specialties_set)

    return workshop


@app.get(
    "/workshops",
    summary="Listar talleres (lista)",
    tags=["Lista", "Talleres"],
)
def list_workshops():
    """Devuelve la lista `workshops_list` con todos los talleres registrados."""
    return workshops_list


@app.get(
    "/workshops/recommended",
    summary="Recomendar talleres por categoría (lista + conjunto)",
    tags=["Lista", "Conjunto", "Talleres"],
)
def recommended_workshops(problem_category: str):
    """
    Estructuras de datos usadas:
    - Lista `workshops_list` para iterar sobre todos los talleres.
    - Conjunto (set por comprensión) para comparar especialidades sin importar mayúsculas.
    """
    recommended = [
        w for w in workshops_list
        if problem_category.upper() in {s.upper() for s in w["specialties"]}
    ]
    return {"category": problem_category, "recommended": recommended}


# -------- DIAGNÓSTICO (LISTA + PILA + ARREGLOS + DICCIONARIO) --------

@app.post(
    "/diagnosis/start",
    summary="Iniciar diagnóstico (lista + pila + arreglos)",
    tags=["Lista", "Pila", "Arreglos", "Diagnóstico"],
)
def start_diagnosis(data: DiagnosisStart):
    """
    Estructuras de datos usadas:
    - Lista `messages` para guardar el historial de la conversación.
    - Pila `undo_stack` para registrar acciones y poder deshacer.
    - Arreglo `urgency_levels` para mapear la urgencia.
    - Arreglo `base_cost_range` para el rango [costo_min, costo_max].
    - Diccionario `diagnosis_sessions` para guardar la sesión por id.
    """
    session_id = str(uuid4())
    messages = [f"Usuario: {data.initial_symptom}"]  # LISTA

    # Clasificación muy simple usando un arreglo de urgencia
    if "freno" in data.initial_symptom.lower():
        category = "FRENOS"
        urgency = urgency_levels[1]  # "AMARILLO"
    else:
        category = "GENERAL"
        urgency = urgency_levels[0]  # "VERDE"

    session = {
        "id": session_id,
        "vehicle_id": data.vehicle_id,
        "messages": messages,
        "category": category,
        "urgency": urgency,
        "estimated_cost_range": base_cost_range,  # ARREGLO de costos
    }

    diagnosis_sessions[session_id] = session       # DICCIONARIO
    undo_stack.append({"action": "start_session", "session_id": session_id})  # PILA

    return session


@app.post(
    "/diagnosis/{session_id}/message",
    summary="Agregar mensaje a diagnóstico (lista + pila)",
    tags=["Lista", "Pila", "Diagnóstico"],
)
def add_message(session_id: str, data: DiagnosisMessage):
    """
    Estructuras de datos usadas:
    - Lista `messages` dentro de la sesión para guardar el nuevo mensaje.
    - Pila `undo_stack` para poder deshacer la operación si se requiere.
    """
    session = diagnosis_sessions.get(session_id)
    if not session:
        return {"error": "Sesión no encontrada"}

    session["messages"].append(f"Usuario: {data.text}")  # LISTA
    undo_stack.append({"action": "add_message", "session_id": session_id})  # PILA

    return session


@app.get(
    "/diagnosis/{session_id}",
    summary="Consultar sesión de diagnóstico (diccionario + lista)",
    tags=["Diagnóstico", "Diccionario", "Lista"],
)
def get_session(session_id: str):
    """
    Estructuras de datos usadas:
    - Diccionario `diagnosis_sessions` para recuperar la sesión por id.
    - Lista `messages` dentro de la sesión para ver el historial.
    """
    session = diagnosis_sessions.get(session_id)
    if not session:
        return {"error": "Sesión no encontrada"}
    return session


@app.post(
    "/diagnosis/undo",
    summary="Deshacer última acción de diagnóstico (pila)",
    tags=["Pila", "Diagnóstico"],
)
def undo_last_action():
    """
    Estructura de datos usada:
    - Pila `undo_stack` para aplicar una política LIFO (Last In, First Out)
      sobre las acciones realizadas en las sesiones de diagnóstico.
    """
    if not undo_stack:
        return {"message": "Nada que deshacer"}

    last_action = undo_stack.pop()  # PILA (LIFO)
    action = last_action["action"]
    session_id = last_action["session_id"]

    if action == "add_message":
        session = diagnosis_sessions.get(session_id)
        if session and session["messages"]:
            session["messages"].pop()
    elif action == "start_session":
        diagnosis_sessions.pop(session_id, None)

    return {"message": "Acción deshecha", "last_action": last_action}


# -------- CITAS (COLA) --------

@app.post(
    "/appointments",
    summary="Crear cita (cola FIFO)",
    tags=["Cola", "Citas"],
)
def create_appointment(data: AppointmentCreate):
    """
    Estructura de datos usada:
    - Cola `appointments_queue` (deque) para almacenar las citas en orden FIFO.
    """
    appointment = {
        "id": str(uuid4()),
        "vehicle_id": data.vehicle_id,
        "workshop_id": data.workshop_id,
        "date": data.date,
        "time": data.time,
    }
    appointments_queue.append(appointment)   # COLA (FIFO)
    return appointment


@app.get(
    "/appointments/next",
    summary="Obtener siguiente cita (cola FIFO)",
    tags=["Cola", "Citas"],
)
def get_next_appointment():
    """
    Estructura de datos usada:
    - Cola `appointments_queue` con operación `popleft()` para obtener la
      siguiente cita en orden FIFO (First In, First Out).
    """
    if not appointments_queue:
        return {"message": "No hay citas pendientes"}

    next_appointment = appointments_queue.popleft()  # COLA (FIFO)
    return {"message": "Siguiente cita a atender", "appointment": next_appointment}


# -------- ÁRBOL DE PROBLEMAS --------

@app.get(
    "/problems/path",
    summary="Buscar síntoma en árbol de problemas (árbol)",
    tags=["Árbol"],
)
def get_problem_path(symptom: str):
    """
    Estructura de datos usada:
    - Árbol `problem_tree` (nodos `ProblemNode` con lista de hijos).
    Se recorre con búsqueda en profundidad para encontrar la ruta hacia un síntoma.
    """
    path = problem_tree.find_path(symptom)
    if not path:
        return {
            "symptom": symptom,
            "path": None,
            "message": "Síntoma no encontrado en el árbol",
        }
    return {"symptom": symptom, "path": path}


@app.get(
    "/problems/tree",
    summary="Obtener árbol completo de problemas (árbol)",
    tags=["Árbol"],
)
def get_problem_tree():
    """
    Devuelve el árbol de problemas completo como JSON
    para poder dibujarlo en el frontend.
    """
    return problem_tree.to_dict()
