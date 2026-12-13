from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from schemas.appointment_schema import AppointmentResponse


class DoctorCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    doctor_name: str = Field(min_length=2, max_length=100)
    description: Optional[str] = Field(default=None, max_length=255)
    status: Literal["Active", "Inactive"] = "Active"


class DoctorUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    doctor_name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    description: Optional[str] = Field(default=None, max_length=255)
    status: Optional[Literal["Active", "Inactive"]] = None


class DoctorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    doctor_id: int
    doctor_name: str
    description: Optional[str] = None
    status: str


class DoctorWithAppointments(DoctorResponse):
    appointments: List[AppointmentResponse] = []
