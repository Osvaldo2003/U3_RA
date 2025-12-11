    # app/models/diagnosis_models.py
from pydantic import BaseModel
from typing import List


class DiagnosisStart(BaseModel):
    vehicle_id: str
    initial_symptom: str


class DiagnosisMessage(BaseModel):
    text: str


class DiagnosisSession(BaseModel):
    id: str
    vehicle_id: str
    messages: List[str]
    category: str
    urgency: str
    estimated_cost_range: List[int]
