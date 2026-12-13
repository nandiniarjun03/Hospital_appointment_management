from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from config.database import Base


class Doctor(Base):
    __tablename__ = "doctors"

    doctor_id = Column(Integer, primary_key=True, autoincrement=True)
    doctor_name = Column(String(100), unique=True, nullable=False)
    description = Column(String(255), nullable=True)
    status = Column(String(20), nullable=False, default="Active")

    appointments = relationship("Appointment", back_populates="doctor", order_by="Appointment.appointment_id")
