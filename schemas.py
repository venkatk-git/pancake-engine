from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    age: int = Field(ge=5, le=120)
    interests: str = Field(min_length=1)
    career_goal: str = Field(min_length=1)
    skill_level: str = Field(min_length=1, max_length=50)
    learning_preference: str = Field(min_length=1)


class UserResponse(BaseModel):
    user_id: int


class RoadmapResponse(BaseModel):
    mermaid: str
    image_path: str
