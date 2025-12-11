# app/models/appointment_models.py
from pydantic import BaseModel


class AppointmentCreate(BaseModel):
    vehicle_id: str
    workshop_id: str
    date: str
    time: str


class Appointment(BaseModel):
    id: str
    vehicle_id: str
    workshop_id: str
    date: str
    time: str
