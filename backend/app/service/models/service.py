from sqlalchemy import Column, String, Text, DateTime, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from app.database import Base


class Service(Base):
    __tablename__ = "services"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False)
    code = Column(String(50), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    item_label = Column(String(50), default="아이템")
    user_label = Column(String(50), default="사용자")
    metadata_schema = Column("metadata_schema", JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    items = relationship("Item", back_populates="service", cascade="all, delete-orphan")
    users = relationship("User", back_populates="service", cascade="all, delete-orphan")
    interactions = relationship("Interaction", back_populates="service", cascade="all, delete-orphan")
    training_jobs = relationship("TrainingJob", back_populates="service", cascade="all, delete-orphan")
    models = relationship("Model", back_populates="service", cascade="all, delete-orphan")


    def __repr__(self):
        return f"<Service(id={self.id}, name={self.name}, code={self.code})>"
