from sqlalchemy import Column, Integer, String, Text

from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    age = Column(Integer, nullable=False)
    interests = Column(Text, nullable=False)
    career_goal = Column(Text, nullable=False)
    skill_level = Column(String(50), nullable=False)
    learning_preference = Column(Text, nullable=False)
