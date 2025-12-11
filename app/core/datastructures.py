# app/core/datastructures.py
from collections import deque
from typing import List, Dict, Set, Optional


# ========= DICCIONARIOS =========
vehicles: Dict[str, dict] = {}
workshops: Dict[str, dict] = {}
diagnosis_sessions: Dict[str, dict] = {}

# ========= LISTAS =========
workshops_list: List[dict] = []      # lista de talleres

# ========= COLA (QUEUE) =========
appointments_queue: deque = deque()  # cola FIFO para citas

# ========= PILA (STACK) =========
undo_stack: List[dict] = []          # pila LIFO para deshacer acciones de diagnóstico

# ========= CONJUNTOS =========
global_specialties: Set[str] = set()  # conjunto global de especialidades únicas

# ========= ARREGLOS (listas usadas como arreglos fijos) =========
urgency_levels = ["VERDE", "AMARILLO", "ROJO"]   # arreglo 1
base_cost_range = [500, 1500]                    # arreglo 2 (min, max)


# ========= ÁRBOL DE PROBLEMAS =========

class ProblemNode:
    def __init__(self, name: str, children: Optional[List["ProblemNode"]] = None):
        self.name = name
        self.children = children or []

    def find_path(self, target: str, path: Optional[List[str]] = None) -> Optional[List[str]]:
        """Búsqueda en profundidad para encontrar la ruta a un síntoma en el árbol."""
        if path is None:
            path = []

        path.append(self.name)

        if self.name.lower() == target.lower():
            return path

        for child in self.children:
            result = child.find_path(target, path.copy())
            if result:
                return result

        return None


problem_tree = ProblemNode("Vehículo", children=[
    ProblemNode("Motor", children=[
        ProblemNode("No enciende"),
        ProblemNode("Se apaga en marcha"),
    ]),
    ProblemNode("Frenos", children=[
        ProblemNode("Pedal esponjoso"),
        ProblemNode("Ruido al frenar"),
    ]),
])
