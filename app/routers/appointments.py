# app/routers/appointments.py
from fastapi import APIRouter
from uuid import uuid4

from app.models import AppointmentCreate, Appointment
from app.core.datastructures import appointments_queue

router = APIRouter()


@router.post("/", response_model=Appointment)
def create_appointment(data: AppointmentCreate):
    appointment = {
        "id": str(uuid4()),
        "vehicle_id": data.vehicle_id,
        "workshop_id": data.workshop_id,
        "date": data.date,
        "time": data.time,
    }
    appointments_queue.append(appointment)  # cola FIFO
    return appointment


@router.get("/next")
def get_next_appointment():
    if not appointments_queue:
        return {"message": "No hay citas pendientes"}
    next_appointment = appointments_queue.popleft()
    return {"message": "Siguiente cita a atender", "appointment": next_appointment}
