from typing import List

from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from config import settings
from config.database import Base, engine, get_db
from config.logger import logger
from models.doctor_model import Doctor
from models.appointment_model import Appointment
from schemas.doctor_schema import (
    DoctorCreate,
    DoctorResponse,
    DoctorUpdate,
    DoctorWithAppointments,
)
from schemas.appointment_schema import AppointmentCreate, AppointmentResponse, AppointmentUpdate, AppointmentWithDoctor
from services import appointment_service, doctor_service

try:
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables are ready")
except SQLAlchemyError as error:
    logger.error(
        f"Could not connect to the database ({type(error).__name__}). "
        f"Check your .env file, that MySQL is running, and that the database {settings.DB_NAME} exists."
    )
    raise

app = FastAPI(title=settings.APP_NAME)


@app.exception_handler(SQLAlchemyError)
def database_error_handler(request: Request, error: SQLAlchemyError):
    logger.error(f"Database error on {request.method} {request.url.path}: {type(error).__name__}")
    return JSONResponse(status_code=500, content={"detail": "A database error occurred"})


@app.post("/doctors", response_model=DoctorResponse, status_code=201)
def create_doctor(doctor_data: DoctorCreate, db: Session = Depends(get_db)):
    return doctor_service.create_doctor(db, doctor_data)


@app.get("/doctors", response_model=List[DoctorResponse])
def get_all_doctors(db: Session = Depends(get_db)):
    return doctor_service.get_all_doctors(db)


@app.get("/doctors/{doctor_id}", response_model=DoctorWithAppointments)
def get_doctor(doctor_id: int, db: Session = Depends(get_db)):
    return doctor_service.get_doctor_or_404(db, doctor_id)


@app.put("/doctors/{doctor_id}", response_model=DoctorResponse)
def update_doctor(doctor_id: int, doctor_data: DoctorUpdate, db: Session = Depends(get_db)):
    return doctor_service.update_doctor(db, doctor_id, doctor_data)


@app.delete("/doctors/{doctor_id}")
def delete_doctor(doctor_id: int, db: Session = Depends(get_db)):
    doctor_service.delete_doctor(db, doctor_id)
    return {"message": f"Doctor with ID {doctor_id} deleted successfully"}


@app.post("/appointments", response_model=AppointmentResponse, status_code=201)
def create_appointment(appointment_data: AppointmentCreate, db: Session = Depends(get_db)):
    return appointment_service.create_appointment(db, appointment_data)


@app.get("/appointments", response_model=List[AppointmentResponse])
def get_all_appointments(db: Session = Depends(get_db)):
    return appointment_service.get_all_appointments(db)


@app.get("/appointments/{appointment_id}", response_model=AppointmentWithDoctor)
def get_appointment(appointment_id: int, db: Session = Depends(get_db)):
    return appointment_service.get_appointment_or_404(db, appointment_id)


@app.put("/appointments/{appointment_id}", response_model=AppointmentResponse)
def update_appointment(appointment_id: int, appointment_data: AppointmentUpdate, db: Session = Depends(get_db)):
    return appointment_service.update_appointment(db, appointment_id, appointment_data)


@app.delete("/appointments/{appointment_id}")
def delete_appointment(appointment_id: int, db: Session = Depends(get_db)):
    appointment_service.delete_appointment(db, appointment_id)
    return {"message": f"Appointment with ID {appointment_id} deleted successfully"}
