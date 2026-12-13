from fastapi import HTTPException
from sqlalchemy.orm import Session

from config.logger import logger
from models.doctor_model import Doctor
from models.appointment_model import Appointment
from schemas.appointment_schema import AppointmentCreate, AppointmentUpdate
from services.doctor_service import save_changes


def get_appointment_or_404(db: Session, appointment_id: int):
    appointment = db.query(Appointment).filter(Appointment.appointment_id == appointment_id).first()
    if appointment is None:
        logger.warning(f"Appointment {appointment_id} was not found")
        raise HTTPException(status_code=404, detail=f"Appointment with ID {appointment_id} not found")
    return appointment


def check_doctor_can_take_appointments(db: Session, doctor_id: int):
    doctor = db.query(Doctor).filter(Doctor.doctor_id == doctor_id).first()
    if doctor is None:
        logger.warning(f"Appointment rejected because doctor {doctor_id} does not exist")
        raise HTTPException(status_code=404, detail=f"Doctor with ID {doctor_id} not found")
    if doctor.status != "Active":
        logger.warning(f"Appointment rejected because doctor {doctor_id} is inactive")
        raise HTTPException(
            status_code=400,
            detail=f"Doctor with ID {doctor_id} is inactive, so appointments cannot be assigned to it",
        )


def create_appointment(db: Session, appointment_data: AppointmentCreate):
    check_doctor_can_take_appointments(db, appointment_data.doctor_id)
    appointment = Appointment(
        patient_name=appointment_data.patient_name,
        consultation_fee=appointment_data.consultation_fee,
        appointment_date=appointment_data.appointment_date,
        doctor_id=appointment_data.doctor_id,
        status=appointment_data.status,
    )
    db.add(appointment)
    save_changes(db, "create a appointment")
    db.refresh(appointment)
    logger.info(f"Created appointment {appointment.appointment_id}")
    return appointment


def get_all_appointments(db: Session):
    return db.query(Appointment).order_by(Appointment.appointment_id).all()


def update_appointment(db: Session, appointment_id: int, appointment_data: AppointmentUpdate):
    appointment = get_appointment_or_404(db, appointment_id)
    if appointment_data.doctor_id is not None and appointment_data.doctor_id != appointment.doctor_id:
        check_doctor_can_take_appointments(db, appointment_data.doctor_id)
        appointment.doctor_id = appointment_data.doctor_id
    if appointment_data.patient_name is not None:
        appointment.patient_name = appointment_data.patient_name
    if appointment_data.consultation_fee is not None:
        appointment.consultation_fee = appointment_data.consultation_fee
    if appointment_data.appointment_date is not None:
        appointment.appointment_date = appointment_data.appointment_date
    if appointment_data.status is not None:
        appointment.status = appointment_data.status
    save_changes(db, f"update appointment {appointment_id}")
    db.refresh(appointment)
    logger.info(f"Updated appointment {appointment_id}")
    return appointment


def delete_appointment(db: Session, appointment_id: int):
    appointment = get_appointment_or_404(db, appointment_id)
    db.delete(appointment)
    save_changes(db, f"delete appointment {appointment_id}")
    logger.info(f"Deleted appointment {appointment_id}")
