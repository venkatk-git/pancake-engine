from sqlalchemy import Boolean, Column, Integer, String, Text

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
    target_role = Column(String(120), nullable=True)
    target_company_tier = Column(String(120), nullable=True)
    preferred_cloud = Column(String(120), nullable=True)
    preferred_language = Column(String(80), nullable=True)
    timeline_months = Column(Integer, nullable=True)
    current_projects = Column(Text, nullable=True)
    strengths = Column(Text, nullable=True)
    weaknesses = Column(Text, nullable=True)
    image_generation_enabled = Column(Boolean, nullable=False, default=False, server_default="0")
