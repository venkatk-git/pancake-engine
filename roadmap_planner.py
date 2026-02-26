import json
import re
from typing import Any

from llm_provider import LLMProviderError, call_llm
from prompt_engine import generate_structured_json_prompt, infer_track

JSON_SYSTEM_MESSAGE = """
You are a strict JSON generator for career roadmaps.
Return only valid JSON matching the requested schema.
No markdown, no prose, no comments.
""".strip()

PHASES = ["Beginner", "Intermediate", "Advanced"]
REQUIRED_KINDS = ("setup", "practice", "debugging", "simulation")


class RoadmapPlanningError(RuntimeError):
    pass


def generate_structured_plan(user) -> dict[str, Any]:
    track = infer_track(user)
    prompt = generate_structured_json_prompt(user)

    try:
        raw = call_llm(
            prompt,
            temperature=0.2,
            max_tokens=1800,
            system_message=JSON_SYSTEM_MESSAGE,
        )
        parsed = _parse_json(raw)
        normalized = _normalize_plan(parsed, track, user)
        _validate_plan(normalized)
        return normalized
    except (LLMProviderError, ValueError, KeyError, TypeError):
        fallback = _fallback_plan(track, user)
        _validate_plan(fallback)
        return fallback


def plan_to_mermaid(plan: dict[str, Any]) -> str:
    lines: list[str] = ["flowchart LR", ""]
    id_lookup: dict[str, list[str]] = {phase: [] for phase in PHASES}

    for phase_index, phase in enumerate(PHASES):
        prefix = chr(ord("A") + phase_index)
        lines.append(f"subgraph {phase}")
        lines.append("direction TB")
        for node_index, node in enumerate(plan["phases"][phase], start=1):
            node_id = f"{prefix}{node_index}"
            id_lookup[phase].append(node_id)

            label = _sanitize_label(str(node.get("label", "Step")))
            kind = str(node.get("kind", "concept")).lower().strip()
            if kind == "milestone":
                lines.append(f"{node_id}(({label}))")
            else:
                lines.append(f"{node_id}[{label}]")
        lines.append("end")
        lines.append("")

    for phase in PHASES:
        lines.extend(_phase_edges(id_lookup[phase]))

    for left_phase, right_phase in zip(PHASES, PHASES[1:]):
        lines.append(f"{id_lookup[left_phase][-1]} --> {id_lookup[right_phase][0]}")

    return "\n".join(lines).strip()


def _phase_edges(ids: list[str]) -> list[str]:
    if len(ids) <= 1:
        return []
    if len(ids) < 5:
        return [f"{left} --> {right}" for left, right in zip(ids, ids[1:])]

    edges = [
        f"{ids[0]} --> {ids[1]}",
        f"{ids[1]} --> {ids[2]}",
        f"{ids[1]} --> {ids[3]}",
        f"{ids[2]} --> {ids[4]}",
        f"{ids[3]} --> {ids[4]}",
    ]
    for i in range(4, len(ids) - 1):
        edges.append(f"{ids[i]} --> {ids[i + 1]}")
    return edges


def _parse_json(raw: str) -> dict[str, Any]:
    text = raw.strip()
    text = re.sub(r"^```(?:json)?\\s*", "", text)
    text = re.sub(r"\\s*```$", "", text)
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("No JSON object found in model output")
    return json.loads(text[start : end + 1])


def _normalize_plan(plan: dict[str, Any], track: str, user) -> dict[str, Any]:
    phases = plan.get("phases")
    if not isinstance(phases, dict):
        raise ValueError("Missing phases object")

    fallback = _fallback_plan(track, user)
    normalized: dict[str, Any] = {"track": plan.get("track", track), "phases": {}}

    for phase in PHASES:
        raw_nodes = phases.get(phase)
        if not isinstance(raw_nodes, list):
            raw_nodes = []

        nodes: list[dict[str, str]] = []
        for node in raw_nodes:
            if not isinstance(node, dict):
                continue
            label = _sanitize_label(str(node.get("label", "")).strip())
            kind = _normalize_kind(str(node.get("kind", "concept")))
            if label:
                nodes.append({"label": label, "kind": kind})

        nodes = _enforce_size(nodes, fallback["phases"][phase])
        nodes = _ensure_required_kinds(nodes, fallback["phases"][phase])
        normalized["phases"][phase] = nodes

    advanced = normalized["phases"]["Advanced"]
    target_role = _sanitize_label(str(getattr(user, "target_role", "") or getattr(user, "career_goal", "") or "Career Role"))
    advanced[-1] = {"label": target_role, "kind": "milestone"}

    return normalized


def _validate_plan(plan: dict[str, Any]) -> None:
    phases = plan.get("phases", {})
    for phase in PHASES:
        nodes = phases.get(phase)
        if not isinstance(nodes, list):
            raise RoadmapPlanningError(f"Phase missing: {phase}")
        if not (6 <= len(nodes) <= 8):
            raise RoadmapPlanningError(f"Phase {phase} must have 6-8 nodes")
        kinds = {str(node.get("kind", "")).lower() for node in nodes if isinstance(node, dict)}
        for required in REQUIRED_KINDS:
            if required not in kinds:
                raise RoadmapPlanningError(f"Phase {phase} missing required kind: {required}")


def _fallback_plan(track: str, user) -> dict[str, Any]:
    role = _sanitize_label(str(getattr(user, "target_role", "") or getattr(user, "career_goal", "") or "Career Role"))
    if track == "Site Reliability Engineering":
        return {
            "track": track,
            "phases": {
                "Beginner": [
                    {"label": "Linux Install", "kind": "setup"},
                    {"label": "CLI Navigation", "kind": "practice"},
                    {"label": "Process Debugging", "kind": "debugging"},
                    {"label": "Shell Scripting", "kind": "concept"},
                    {"label": "Basic Networking", "kind": "concept"},
                    {"label": "Home Lab Sim", "kind": "simulation"},
                    {"label": "Linux Milestone", "kind": "milestone"},
                ],
                "Intermediate": [
                    {"label": "Cloud VM Setup", "kind": "setup"},
                    {"label": "Docker Basics", "kind": "concept"},
                    {"label": "Container Practice", "kind": "practice"},
                    {"label": "Deploy Debugging", "kind": "debugging"},
                    {"label": "CI CD Pipeline", "kind": "project"},
                    {"label": "Prod Sim Drill", "kind": "simulation"},
                    {"label": "Internship Milestone", "kind": "milestone"},
                ],
                "Advanced": [
                    {"label": "Kubernetes Setup", "kind": "setup"},
                    {"label": "Observability Stack", "kind": "concept"},
                    {"label": "Load Test Lab", "kind": "practice"},
                    {"label": "Incident Debugging", "kind": "debugging"},
                    {"label": "Failure Injection", "kind": "simulation"},
                    {"label": "Reliability Project", "kind": "project"},
                    {"label": role, "kind": "milestone"},
                ],
            },
        }

    return {
        "track": track,
        "phases": {
            "Beginner": [
                {"label": "Dev Setup", "kind": "setup"},
                {"label": "Core Concepts", "kind": "concept"},
                {"label": "Guided Practice", "kind": "practice"},
                {"label": "Debug Basics", "kind": "debugging"},
                {"label": "Mini Build", "kind": "project"},
                {"label": "Usage Simulation", "kind": "simulation"},
                {"label": "Foundation Milestone", "kind": "milestone"},
            ],
            "Intermediate": [
                {"label": "Tooling Setup", "kind": "setup"},
                {"label": "Applied Concepts", "kind": "concept"},
                {"label": "Feature Practice", "kind": "practice"},
                {"label": "Integration Debug", "kind": "debugging"},
                {"label": "Project Iteration", "kind": "project"},
                {"label": "Scale Simulation", "kind": "simulation"},
                {"label": "Internship Milestone", "kind": "milestone"},
            ],
            "Advanced": [
                {"label": "Production Setup", "kind": "setup"},
                {"label": "System Design", "kind": "concept"},
                {"label": "Performance Practice", "kind": "practice"},
                {"label": "Failure Debugging", "kind": "debugging"},
                {"label": "Stress Simulation", "kind": "simulation"},
                {"label": "Capstone Project", "kind": "project"},
                {"label": role, "kind": "milestone"},
            ],
        },
    }


def _sanitize_label(label: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9 ]+", " ", label)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    words = cleaned.split()[:4]
    if not words:
        return "Step"
    return " ".join(words)


def _normalize_kind(kind: str) -> str:
    allowed = {"setup", "practice", "debugging", "simulation", "concept", "project", "milestone"}
    lower = kind.strip().lower()
    return lower if lower in allowed else "concept"


def _enforce_size(nodes: list[dict[str, str]], fallback_nodes: list[dict[str, str]]) -> list[dict[str, str]]:
    if len(nodes) < 6:
        for fb in fallback_nodes:
            if len(nodes) >= 6:
                break
            nodes.append(fb)
    if len(nodes) > 8:
        nodes = nodes[:8]
    return nodes


def _ensure_required_kinds(nodes: list[dict[str, str]], fallback_nodes: list[dict[str, str]]) -> list[dict[str, str]]:
    current = {node["kind"] for node in nodes}
    for required in REQUIRED_KINDS:
        if required in current:
            continue
        replacement = next((n for n in fallback_nodes if n["kind"] == required), None)
        if replacement:
            for i, node in enumerate(nodes):
                if node["kind"] not in REQUIRED_KINDS and node["kind"] != "milestone":
                    nodes[i] = replacement
                    break
            else:
                if len(nodes) < 8:
                    nodes.append(replacement)
        current = {node["kind"] for node in nodes}
    if len(nodes) > 8:
        nodes = nodes[:8]
    return nodes
