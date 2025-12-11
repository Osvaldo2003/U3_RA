# app/routers/vehicles.py
from fastapi import APIRouter
from uuid import uuid4

from app.models import VehicleCreate, Vehicle
from app.core.datastructures import vehicles

router = APIRouter()


@router.post("/", response_model=Vehicle)
def create_vehicle(data: VehicleCreate):
    vehicle_id = str(uuid4())
    vehicle = {
        "id": vehicle_id,
        "owner_name": data.owner_name,
        "plate": data.plate,
        "model": data.model,
    }
    vehicles[vehicle_id] = vehicle
    return vehicle


@router.get("/{vehicle_id}", response_model=Vehicle | dict)
def get_vehicle(vehicle_id: str):
    vehicle = vehicles.get(vehicle_id)
    if not vehicle:
        return {"error": "Vehículo no encontrado"}
    return vehicle
