# app/routers/problems.py
from fastapi import APIRouter
from app.core.datastructures import problem_tree

router = APIRouter()


@router.get("/path")
def get_problem_path(symptom: str):
    path = problem_tree.find_path(symptom)
    if not path:
        return {
            "symptom": symptom,
            "path": None,
            "message": "Síntoma no encontrado en el árbol",
        }
    return {"symptom": symptom, "path": path}
