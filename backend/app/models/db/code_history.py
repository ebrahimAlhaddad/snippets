from sqlalchemy import Column, String, Integer, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from datetime import datetime
from app.models.db.base import Base


class CodeHistory(Base):
    ### implementation sanitized for privacy ###
