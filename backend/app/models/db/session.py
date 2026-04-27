from sqlalchemy import Column, String, Integer, DateTime
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
import uuid
from datetime import datetime
from app.models.db.base import Base

class Session(Base):
        ### implementation sanitized for privacy ###
