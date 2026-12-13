from sqlalchemy import CheckConstraint, Column, Date, DECIMAL, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from config.database import Base


class Appointment(Base):
    __tablename__ = "appointments"
    __table_args__ = (CheckConstraint("consultation_fee > 0", name="check_consultation_fee_positive"),)

    appointment_id = Column(Integer, primary_key=True, autoincrement=True)
    patient_name = Column(String(150), nullable=False)
    consultation_fee = Column(DECIMAL(12, 2, asdecimal=False), nullable=False)
    appointment_date = Column(Date, nullable=False)
    doctor_id = Column(Integer, ForeignKey("doctors.doctor_id"), nullable=False)
    status = Column(String(20), nullable=False, default="Active")

    doctor = relationship("Doctor", back_populates="appointments")
