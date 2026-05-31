from datetime import datetime
from sqlalchemy import Integer, String, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base

class IngestionLog(Base):
    __tablename__ = "ingestion_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    filename: Mapped[str] = mapped_column(String, nullable=False)
    total_pages: Mapped[int] = mapped_column(Integer, nullable=False)
    total_chunks: Mapped[int] = mapped_column(Integer, nullable=False)
    pypdf_pages: Mapped[int] = mapped_column(Integer, default=0)   
    ocr_pages: Mapped[int] = mapped_column(Integer, default=0)     
    failed_pages: Mapped[int] = mapped_column(Integer, default=0)  
    ingested_by: Mapped[str] = mapped_column(String, default="anonymous")
    status: Mapped[str] = mapped_column(String, default="success")
    error_message: Mapped[str] = mapped_column(String, nullable=True)
    ingested_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )