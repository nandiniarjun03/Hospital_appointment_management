from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from config.logger import logger
from models.doctor_model import Doctor
from schemas.doctor_schema import DoctorCreate, DoctorUpdate


def save_changes(db: Session, action: str):
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        logger.error(f"Integrity error while trying to {action}")
        raise HTTPException(status_code=409, detail="This change conflicts with existing data")
    except SQLAlchemyError as error:
        db.rollback()
        logger.error(f"Database error while trying to {action}: {type(error).__name__}")
        raise HTTPException(status_code=500, detail="A database error occurred")


def get_doctor_or_404(db: Session, doctor_id: int):
    doctor = db.query(Doctor).filter(Doctor.doctor_id == doctor_id).first()
    if doctor is None:
        logger.warning(f"Doctor {doctor_id} was not found")
        raise HTTPException(status_code=404, detail=f"Doctor with ID {doctor_id} not found")
    return doctor


def check_name_is_free(db: Session, doctor_name: str, current_id: int = 0):
    existing = db.query(Doctor).filter(func.lower(Doctor.doctor_name) == doctor_name.lower()).first()
    if existing is not None and existing.doctor_id != current_id:
        logger.warning(f"Duplicate doctor name rejected: {doctor_name}")
        raise HTTPException(status_code=409, detail=f"Doctor name '{doctor_name}' already exists")


def create_doctor(db: Session, doctor_data: DoctorCreate):
    check_name_is_free(db, doctor_data.doctor_name)
    doctor = Doctor(
        doctor_name=doctor_data.doctor_name,
        description=doctor_data.description,
        status=doctor_data.status,
    )
    db.add(doctor)
    save_changes(db, "create a doctor")
    db.refresh(doctor)
    logger.info(f"Created doctor {doctor.doctor_id}")
    return doctor


def get_all_doctors(db: Session):
    return db.query(Doctor).order_by(Doctor.doctor_id).all()


def update_doctor(db: Session, doctor_id: int, doctor_data: DoctorUpdate):
    doctor = get_doctor_or_404(db, doctor_id)
    if doctor_data.doctor_name is not None:
        check_name_is_free(db, doctor_data.doctor_name, doctor_id)
        doctor.doctor_name = doctor_data.doctor_name
    if doctor_data.description is not None:
        doctor.description = doctor_data.description
    if doctor_data.status is not None:
        doctor.status = doctor_data.status
    save_changes(db, f"update doctor {doctor_id}")
    db.refresh(doctor)
    logger.info(f"Updated doctor {doctor_id}")
    return doctor


def delete_doctor(db: Session, doctor_id: int):
    doctor = get_doctor_or_404(db, doctor_id)
    appointment_count = len(doctor.appointments)
    if appointment_count > 0:
        logger.warning(f"Blocked deleting doctor {doctor_id} because it has {appointment_count} appointments")
        raise HTTPException(
            status_code=409,
            detail=f"Doctor with ID {doctor_id} cannot be deleted because it has {appointment_count} appointment(s)",
        )
    db.delete(doctor)
    save_changes(db, f"delete doctor {doctor_id}")
    logger.info(f"Deleted doctor {doctor_id}")
