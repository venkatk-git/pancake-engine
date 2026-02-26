def generate_prompt(user) -> str:
    track = infer_track(user)
    return f"""
Generate a structured, production-level roadmap for: {track}.

Output rules:
- Start with: flowchart TD
- Use ONLY --> for arrows
- No markdown
- No comments
- No extra text
- Use subgraphs: Beginner, Intermediate, Advanced
- Node IDs must be simple: A1, A2, B1, B2, C1...
- 5-7 nodes per phase
- Final node must represent target career role
- Use double circle (( )) for major milestones
- Labels max 4 words
- Use plain text only (no special characters like < > {{ }})

Domain focus requirements:
{_track_constraints(track)}

User Profile:
Name: {user.name}
Age: {user.age}
Interests: {_value_or_unknown(user.interests)}
Career Goal: {_value_or_unknown(user.career_goal)}
Current Skill Level: {_value_or_unknown(user.skill_level)}
Learning Preference: {_value_or_unknown(user.learning_preference)}
Target Role: {_value_or_unknown(getattr(user, "target_role", None))}
Target Company Tier: {_value_or_unknown(getattr(user, "target_company_tier", None))}
Preferred Cloud: {_value_or_unknown(getattr(user, "preferred_cloud", None))}
Preferred Language: {_value_or_unknown(getattr(user, "preferred_language", None))}
Timeline Months: {_value_or_unknown(str(getattr(user, "timeline_months", "") or ""))}
Current Projects: {_value_or_unknown(getattr(user, "current_projects", None))}
Strengths: {_value_or_unknown(getattr(user, "strengths", None))}
Weaknesses: {_value_or_unknown(getattr(user, "weaknesses", None))}

Quality requirements:
- Avoid generic or unrelated tracks
- Keep progression realistic for a college student
- Emphasize practical projects and milestones
- Reflect user strengths and close user weaknesses
""".strip()


def infer_track(user) -> str:
    combined = " ".join(
        [
            user.career_goal or "",
            user.interests or "",
            getattr(user, "target_role", "") or "",
        ]
    ).lower()
    if any(token in combined for token in ["sre", "site reliability", "devops", "kubernetes", "observability"]):
        return "Site Reliability Engineering"
    if any(token in combined for token in ["machine learning", "ml", "ai", "deep learning", "llm"]):
        return "Machine Learning Engineering"
    if any(token in combined for token in ["backend", "api", "microservices", "distributed systems"]):
        return "Backend Engineering"
    return "Software Engineering"


def _track_constraints(track: str) -> str:
    if track == "Site Reliability Engineering":
        return (
            "- Linux mastery\n"
            "- Networking fundamentals\n"
            "- Cloud infrastructure\n"
            "- Containers and Kubernetes\n"
            "- CI CD pipelines\n"
            "- Infrastructure as Code\n"
            "- Monitoring and Observability\n"
            "- Incident response\n"
            "- Scalability and reliability principles"
        )
    if track == "Machine Learning Engineering":
        return (
            "- Python and data foundations\n"
            "- ML fundamentals and model evaluation\n"
            "- Data pipelines and feature engineering\n"
            "- Model serving and APIs\n"
            "- MLOps and monitoring\n"
            "- Experiment tracking and reproducibility\n"
            "- Deployment and scaling"
        )
    if track == "Backend Engineering":
        return (
            "- Language and framework depth\n"
            "- API design and contracts\n"
            "- Databases and caching\n"
            "- Testing and observability\n"
            "- System design and scalability\n"
            "- CI CD and deployment"
        )
    return (
        "- Programming fundamentals\n"
        "- Data structures and algorithms\n"
        "- Version control and collaboration\n"
        "- Project building and testing\n"
        "- Deployment and operations"
    )


def generate_structured_json_prompt(user) -> str:
    track = infer_track(user)
    return f"""
Generate a realistic skill-layered roadmap as JSON for: {track}.

Return ONLY JSON with this exact shape:
{{
  "track": "string",
  "phases": {{
    "Beginner": [{{"label": "string", "kind": "setup|practice|debugging|simulation|concept|project|milestone"}}],
    "Intermediate": [{{"label": "string", "kind": "setup|practice|debugging|simulation|concept|project|milestone"}}],
    "Advanced": [{{"label": "string", "kind": "setup|practice|debugging|simulation|concept|project|milestone"}}]
  }}
}}

Hard constraints:
- 6-8 nodes per phase
- no topic jumping; strictly layered progression
- include setup, practice, debugging, simulation in each phase
- final Advanced node must be milestone for target role
- labels concise (max 4 words)
- no markdown

User Profile:
Name: {user.name}
Age: {user.age}
Interests: {_value_or_unknown(user.interests)}
Career Goal: {_value_or_unknown(user.career_goal)}
Current Skill Level: {_value_or_unknown(user.skill_level)}
Learning Preference: {_value_or_unknown(user.learning_preference)}
Target Role: {_value_or_unknown(getattr(user, "target_role", None))}
Target Company Tier: {_value_or_unknown(getattr(user, "target_company_tier", None))}
Preferred Cloud: {_value_or_unknown(getattr(user, "preferred_cloud", None))}
Preferred Language: {_value_or_unknown(getattr(user, "preferred_language", None))}
Timeline Months: {_value_or_unknown(str(getattr(user, "timeline_months", "") or ""))}
Current Projects: {_value_or_unknown(getattr(user, "current_projects", None))}
Strengths: {_value_or_unknown(getattr(user, "strengths", None))}
Weaknesses: {_value_or_unknown(getattr(user, "weaknesses", None))}
""".strip()


def _value_or_unknown(value: str | None) -> str:
    if value is None:
        return "Not specified"
    cleaned = value.strip()
    return cleaned if cleaned else "Not specified"
