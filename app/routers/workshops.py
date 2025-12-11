# app/routers/workshops.py
from fastapi import APIRouter
from uuid import uuid4
from typing import List

from app.models import WorkshopCreate, Workshop
from app.core.datastructures import workshops, workshops_list, global_specialties

router = APIRouter()


@router.post("/", response_model=Workshop)
def create_workshop(data: WorkshopCreate):
    workshop_id = str(uuid4())
    specialties_set = set(data.specialties)

    workshop = {
        "id": workshop_id,
        "name": data.name,
        "city": data.city,
        "specialties": list(specialties_set),
    }

    workshops[workshop_id] = workshop
    workshops_list.append(workshop)
    global_specialties.update(specialties_set)

    return workshop


@router.get("/", response_model=List[Workshop])
def list_workshops():
    return workshops_list


@router.get("/recommended")
def recommended_workshops(problem_category: str):
    recommended = [
        w for w in workshops_list
        if problem_category.upper() in {s.upper() for s in w["specialties"]}
    ]
    return {"category": problem_category, "recommended": recommended}
