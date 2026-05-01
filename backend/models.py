from sqlalchemy import Column, Integer, String, Boolean, DateTime
from datetime import datetime, timezone
from database import Base

class EvaluationResult(Base):
    __tablename__ = "evaluation_results"

    id = Column(Integer, primary_key=True, index=True)
    agent_model = Column(String, index=True)
    is_pass = Column(Boolean)
    ai_answer = Column(String)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))
