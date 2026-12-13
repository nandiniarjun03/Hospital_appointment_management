from datetime import date, datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


def parse_iso_date(value):
    if value is None or isinstance(value, date):
        return value
    if isinstance(value, str) and len(value) == 10:
        try:
            return datetime.strptime(value, "%Y-%m-%d").date()
        except ValueError:
            pass
    raise ValueError("appointment_date must be a valid date in YYYY-MM-DD format")


class AppointmentCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    patient_name: str = Field(min_length=2, max_length=150)
    consultation_fee: float = Field(gt=0, le=9999999999.99)
    appointment_date: date
    doctor_id: int = Field(gt=0)
    status: Literal["Active", "Inactive"] = "Active"

    @field_validator("appointment_date", mode="before")
    @classmethod
    def check_appointment_date(cls, value):
        return parse_iso_date(value)


class AppointmentUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    patient_name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    consultation_fee: Optional[float] = Field(default=None, gt=0, le=9999999999.99)
    appointment_date: Optional[date] = None
    doctor_id: Optional[int] = Field(default=None, gt=0)
    status: Optional[Literal["Active", "Inactive"]] = None

    @field_validator("appointment_date", mode="before")
    @classmethod
    def check_appointment_date(cls, value):
        return parse_iso_date(value)


class AppointmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    appointment_id: int
    patient_name: str
    consultation_fee: float
    appointment_date: date
    doctor_id: int
    status: str


class DoctorInfo(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    doctor_id: int
    doctor_name: str
    description: Optional[str] = None
    status: str


class AppointmentWithDoctor(AppointmentResponse):
    doctor: DoctorInfo
