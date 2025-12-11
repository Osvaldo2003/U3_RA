# app/models/vehicle_models.py
from pydantic import BaseModel


class VehicleCreate(BaseModel):
    owner_name: str
    plate: str
    model: str


class Vehicle(BaseModel):
    id: str
    owner_name: str
    plate: str
    model: str
