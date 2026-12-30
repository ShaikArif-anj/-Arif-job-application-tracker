from datetime import date, datetime
from sqlalchemy import String, Text, Date, DateTime, CheckConstraint, func
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base

class Application(Base):
    __tablename__ = "applications"
    __table_args__ = (CheckConstraint("status IN ('Applied','Interview','Offer','Rejected')", name="valid_application_status"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    company: Mapped[str] = mapped_column(String(150), nullable=False)
    role: Mapped[str] = mapped_column(String(150), nullable=False)
    date_applied: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    job_link: Mapped[str | None] = mapped_column(Text)
    notes: Mapped[str | None] = mapped_column(Text)
    resume_path: Mapped[str | None] = mapped_column(String(80))
    resume_name: Mapped[str | None] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
