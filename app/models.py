import enum
from sqlalchemy import Column, Integer, String, Enum
from .database import Base


class PriorityEnum(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"


class StatusEnum(str, enum.Enum):
    open = "open"
    complete = "complete"


class Todo(Base):
    __tablename__ = "todos"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    priority = Column(String(10), nullable=False, default=PriorityEnum.medium.value)
    status = Column(String(10), nullable=False, default=StatusEnum.open.value)
