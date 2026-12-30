from datetime import date
from enum import Enum
from pydantic import BaseModel, Field, ConfigDict, field_validator, HttpUrl

class Status(str, Enum):
    applied = "Applied"
    interview = "Interview"
    offer = "Offer"
    rejected = "Rejected"

class ApplicationInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    company: str = Field(min_length=1, max_length=150)
    role: str = Field(min_length=1, max_length=150)
    date_applied: date
    status: Status
    job_link: HttpUrl | None = None
    notes: str | None = Field(default=None, max_length=5000)

    @field_validator("date_applied")
    @classmethod
    def no_future_date(cls, value):
        if value > date.today():
            raise ValueError("Applied date cannot be in the future")
        return value

class ApplicationOut(ApplicationInput):
    model_config = ConfigDict(from_attributes=True)
    id: int
    resume_name: str | None = None

class Dashboard(BaseModel):
    total: int
    Applied: int
    Interview: int
    Offer: int
    Rejected: int
