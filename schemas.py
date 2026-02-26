from typing import Optional

from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    age: int = Field(ge=5, le=120)
    interests: str = Field(min_length=1)
    career_goal: str = Field(min_length=1)
    skill_level: str = Field(min_length=1, max_length=50)
    learning_preference: str = Field(min_length=1)
    target_role: Optional[str] = Field(default=None, max_length=120)
    target_company_tier: Optional[str] = Field(default=None, max_length=120)
    preferred_cloud: Optional[str] = Field(default=None, max_length=120)
    preferred_language: Optional[str] = Field(default=None, max_length=80)
    timeline_months: Optional[int] = Field(default=None, ge=1, le=120)
    current_projects: Optional[str] = None
    strengths: Optional[str] = None
    weaknesses: Optional[str] = None


class UserResponse(BaseModel):
    user_id: int


class RoadmapResponse(BaseModel):
    mermaid: str
    image_path: Optional[str] = None


class ImageGenerationToggleRequest(BaseModel):
    enabled: bool


class ImageGenerationToggleResponse(BaseModel):
    user_id: int
    image_generation_enabled: bool


class UserProfileUpdate(BaseModel):
    interests: Optional[str] = None
    career_goal: Optional[str] = None
    skill_level: Optional[str] = Field(default=None, max_length=50)
    learning_preference: Optional[str] = None
    target_role: Optional[str] = Field(default=None, max_length=120)
    target_company_tier: Optional[str] = Field(default=None, max_length=120)
    preferred_cloud: Optional[str] = Field(default=None, max_length=120)
    preferred_language: Optional[str] = Field(default=None, max_length=80)
    timeline_months: Optional[int] = Field(default=None, ge=1, le=120)
    current_projects: Optional[str] = None
    strengths: Optional[str] = None
    weaknesses: Optional[str] = None
