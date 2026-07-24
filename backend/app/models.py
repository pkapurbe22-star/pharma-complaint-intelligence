from datetime import datetime
from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base


class Complaint(Base):
    __tablename__ = "complaints"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    complaint_no: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    product_name: Mapped[str] = mapped_column(String(160))
    batch_no: Mapped[str] = mapped_column(String(80))
    customer_name: Mapped[str] = mapped_column(String(160))
    country: Mapped[str] = mapped_column(String(80), default="India")
    received_date: Mapped[str] = mapped_column(String(16))
    description: Mapped[str] = mapped_column(Text)
    source: Mapped[str] = mapped_column(String(40), default="Email")
    status: Mapped[str] = mapped_column(String(40), default="New")
    severity: Mapped[str] = mapped_column(String(24), default="Medium")
    category: Mapped[str] = mapped_column(String(100), default="Unclassified")
    ai_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_reasoning: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
