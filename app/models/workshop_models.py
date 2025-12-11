# app/models/workshop_models.py
from pydantic import BaseModel
from typing import List


class WorkshopCreate(BaseModel):
    name: str
    city: str
    specialties: List[str]


class Workshop(BaseModel):
    id: str
    name: str
    city: str
    specialties: List[str]
