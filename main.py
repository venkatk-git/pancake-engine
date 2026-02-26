import os

from fastapi import Depends, FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from config import ROADMAPS_DIR
from database import Base, SessionLocal, engine
from diagram_renderer import MermaidRenderError, render_mermaid_to_image
from mermaid_validator import MermaidValidationError, validate_mermaid
from models import User
from roadmap_planner import RoadmapPlanningError, generate_structured_plan, plan_to_mermaid
from schemas import (
    ImageGenerationToggleRequest,
    ImageGenerationToggleResponse,
    RoadmapResponse,
    UserCreate,
    UserProfileUpdate,
    UserResponse,
)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Learning Roadmap API", version="1.0.0")
app.mount("/roadmaps", StaticFiles(directory=ROADMAPS_DIR), name="roadmaps")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/create-user", response_model=UserResponse)
def create_user(user_data: UserCreate, db: Session = Depends(get_db)):
    user = User(**user_data.model_dump())
    db.add(user)
    db.commit()
    db.refresh(user)
    return UserResponse(user_id=user.id)


@app.patch("/users/{user_id}/image-generation", response_model=ImageGenerationToggleResponse)
def set_image_generation(user_id: int, payload: ImageGenerationToggleRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.image_generation_enabled = payload.enabled
    db.commit()
    db.refresh(user)
    return ImageGenerationToggleResponse(
        user_id=user.id,
        image_generation_enabled=user.image_generation_enabled,
    )


@app.patch("/users/{user_id}/profile", response_model=UserResponse)
def update_user_profile(user_id: int, payload: UserProfileUpdate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    updates = payload.model_dump(exclude_unset=True)
    for key, value in updates.items():
        setattr(user, key, value)

    db.commit()
    db.refresh(user)
    return UserResponse(user_id=user.id)


@app.get("/generate-roadmap/{user_id}", response_model=RoadmapResponse)
def generate_roadmap(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    try:
        plan = generate_structured_plan(user)
        mermaid_code = validate_mermaid(plan_to_mermaid(plan))
        image_path = None
        if user.image_generation_enabled:
            image_path = render_mermaid_to_image(mermaid_code)
    except (RoadmapPlanningError, MermaidValidationError, MermaidRenderError) as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return RoadmapResponse(
        mermaid=mermaid_code,
        image_path=f"/roadmaps/{os.path.basename(image_path)}" if image_path else None,
    )


def _ensure_user_table_columns() -> None:
    inspector = inspect(engine)
    if "users" not in inspector.get_table_names():
        return

    user_columns = {column["name"] for column in inspector.get_columns("users")}
    migrations = [
        ("image_generation_enabled", "ALTER TABLE users ADD COLUMN image_generation_enabled BOOLEAN NOT NULL DEFAULT 0"),
        ("target_role", "ALTER TABLE users ADD COLUMN target_role VARCHAR(120)"),
        ("target_company_tier", "ALTER TABLE users ADD COLUMN target_company_tier VARCHAR(120)"),
        ("preferred_cloud", "ALTER TABLE users ADD COLUMN preferred_cloud VARCHAR(120)"),
        ("preferred_language", "ALTER TABLE users ADD COLUMN preferred_language VARCHAR(80)"),
        ("timeline_months", "ALTER TABLE users ADD COLUMN timeline_months INTEGER"),
        ("current_projects", "ALTER TABLE users ADD COLUMN current_projects TEXT"),
        ("strengths", "ALTER TABLE users ADD COLUMN strengths TEXT"),
        ("weaknesses", "ALTER TABLE users ADD COLUMN weaknesses TEXT"),
    ]
    with engine.begin() as connection:
        for column_name, sql in migrations:
            if column_name not in user_columns:
                connection.execute(text(sql))


_ensure_user_table_columns()
