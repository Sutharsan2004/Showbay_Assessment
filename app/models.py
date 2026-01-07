from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime

class Task(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(index=True) # Indexed for faster lookups 
    description: str
    ai_summary: Optional[str] = Field(default=None) # Populated by External API
    is_completed: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)