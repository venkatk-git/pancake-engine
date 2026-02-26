def generate_prompt(user) -> str:
    return f"""
You are an expert learning architect.

Generate a personalized learning roadmap in Mermaid flowchart format.

STRICT RULES:
- Output ONLY Mermaid syntax
- Start with: flowchart TD
- No explanations
- No markdown
- No comments
- No extra text

User Profile:
Name: {user.name}
Age: {user.age}
Interests: {user.interests}
Career Goal: {user.career_goal}
Current Skill Level: {user.skill_level}
Learning Preference: {user.learning_preference}

Structure:
- Beginner -> Intermediate -> Advanced
- Include milestones
- Logical dependencies
- Use Mermaid-safe labels (plain text only; no < > {{ }} in label text)
- For labeled edges use exactly: A -->|label| B
""".strip()
