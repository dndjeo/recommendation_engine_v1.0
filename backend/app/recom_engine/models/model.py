from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, JSON, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from app.database import Base


class Model(Base):
    __tablename__ = "models"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    service_id = Column(UUID(as_uuid=True), ForeignKey("services.id", ondelete="CASCADE"), nullable=False)
    training_job_id = Column(UUID(as_uuid=True), ForeignKey("training_jobs.id", ondelete="SET NULL"), nullable=True)
    algorithm = Column(String(100), nullable=False)
    version = Column(Integer, nullable=False)
    file_path = Column(String(500), nullable=True)
    is_active = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    service = relationship("Service", back_populates="models")
    training_job = relationship("TrainingJob", back_populates="models")
    metrics = relationship("ModelMetric", back_populates="model", cascade="all, delete-orphan")
    recommendations = relationship("Recommendation", back_populates="model")

    def __repr__(self):
        return f"<Model(id={self.id}, algorithm={self.algorithm}, version={self.version})>"


class ModelMetric(Base):
    __tablename__ = "model_metrics"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    model_id = Column(UUID(as_uuid=True), ForeignKey("models.id", ondelete="CASCADE"), nullable=False)
    metric_name = Column(String(100), nullable=False)
    metric_value = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    model = relationship("Model", back_populates="metrics")

    def __repr__(self):
        return f"<ModelMetric(name={self.metric_name}, value={self.metric_value})>"


class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    service_id = Column(UUID(as_uuid=True), ForeignKey("services.id", ondelete="CASCADE"), nullable=False)
    model_id = Column(UUID(as_uuid=True), ForeignKey("models.id", ondelete="SET NULL"), nullable=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    recommended_items = Column(JSON, nullable=False)  # [{"item_id": "...", "score": 0.95}, ...]
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    model = relationship("Model", back_populates="recommendations")
    user = relationship("User", back_populates="recommendations")

    def __repr__(self):
        return f"<Recommendation(id={self.id}, user_id={self.user_id})>"
