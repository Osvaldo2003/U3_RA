# app/main.py
from fastapi import FastAPI
from .routers import vehicles, workshops, diagnosis, appointments, problems

app = FastAPI(
    title="AutoDiag DS API",
    description="API de ejemplo para estructuras de datos (listas, pila, cola, árbol, conjunto, diccionario, arreglos).",
    version="1.0.0",
)

# Incluir routers con prefijos
app.include_router(vehicles.router, prefix="/vehicles", tags=["Vehicles"])
app.include_router(workshops.router, prefix="/workshops", tags=["Workshops"])
app.include_router(diagnosis.router, prefix="/diagnosis", tags=["Diagnosis"])
app.include_router(appointments.router, prefix="/appointments", tags=["Appointments"])
app.include_router(problems.router, prefix="/problems", tags=["Problems"])


@app.get("/")
def root():
    return {"message": "AutoDiag DS API funcionando"}
