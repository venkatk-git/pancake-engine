import os

from fastapi import Depends, FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from config import ROADMAPS_DIR
from database import Base, SessionLocal, engine
from diagram_renderer import MermaidRenderError, render_mermaid_to_image
from llm_provider import LLMProviderError, call_llm
from mermaid_validator import MermaidValidationError, validate_mermaid
from models import User
from prompt_engine import generate_prompt
from schemas import RoadmapResponse, UserCreate, UserResponse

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


@app.get("/generate-roadmap/{user_id}", response_model=RoadmapResponse)
def generate_roadmap(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    prompt = generate_prompt(user)

    try:
        raw_output = call_llm(prompt)
        mermaid_code = validate_mermaid(raw_output)
        try:
            image_path = render_mermaid_to_image(mermaid_code)
        except MermaidRenderError as render_exc:
            repair_prompt = _build_repair_prompt(mermaid_code, str(render_exc))
            repaired_output = call_llm(
                repair_prompt,
                temperature=0.1,
                max_tokens=1400,
                system_message=(
                    "You repair invalid Mermaid flowchart syntax. "
                    "Return only corrected Mermaid starting with flowchart TD."
                ),
            )
            mermaid_code = validate_mermaid(repaired_output)
            image_path = render_mermaid_to_image(mermaid_code)
    except (LLMProviderError, MermaidValidationError, MermaidRenderError) as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return RoadmapResponse(
        mermaid=mermaid_code,
        image_path=f"/roadmaps/{os.path.basename(image_path)}",
    )


def _build_repair_prompt(mermaid_code: str, parser_error: str) -> str:
    return f"""
Fix this Mermaid flowchart so it is valid Mermaid syntax.

STRICT RULES:
- Return ONLY Mermaid syntax
- Start with: flowchart TD
- Preserve roadmap meaning and dependency order
- Use valid flowchart node syntax and edge labels only
- Do not include markdown fences

Parser error:
{parser_error}

Invalid Mermaid:
{mermaid_code}
""".strip()
