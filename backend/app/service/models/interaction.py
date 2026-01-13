from sqlalchemy import Column, String, Float, DateTime, JSON, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from app.database import Base


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    service_id = Column(UUID(as_uuid=True), ForeignKey("services.id", ondelete="CASCADE"), nullable=False)
    user_external_id = Column(String(255), nullable=False)
    item_external_id = Column(String(255), nullable=False)
    interaction_type = Column(String(50), nullable=False)
    value = Column(Float, nullable=True)
    meta_data = Column("metadata", JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    service = relationship("Service", back_populates="interactions")

    # Indexes for query performance
    __table_args__ = (
        Index('ix_interactions_user_external_id', 'service_id', 'user_external_id'),
        Index('ix_interactions_item_external_id', 'service_id', 'item_external_id'),
    )

    def __repr__(self):
        return f"<Interaction(id={self.id}, user={self.user_external_id}, item={self.item_external_id}, type={self.interaction_type})>"
