"""SkillFinder Studio API — FastAPI + Python standard library persistence."""
from __future__ import annotations

import json
import os
import re
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
DATA_FILE = DATA_DIR / "skillfinder_data.json"
DATA_DIR.mkdir(exist_ok=True)
LOCK = threading.RLock()

# These are the existing client-side feature stores. No extra database or framework
# is introduced: durable server-side state is a small JSON document.
ALLOWED_KEYS = {"sf_history_v1", "sf_progress_v1", "sf_chat_v1", "sf_challenge_v1", "sf_prefs_v1"}
DEFAULT_DATA: dict[str, Any] = {key: None for key in ALLOWED_KEYS}


def read_store() -> dict[str, Any]:
    with LOCK:
        if not DATA_FILE.exists():
            return {}
        try:
            value = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            return value if isinstance(value, dict) else {}
        except (OSError, json.JSONDecodeError):
            return {}


def write_store(data: dict[str, Any]) -> None:
    with LOCK:
        temp = DATA_FILE.with_suffix(".tmp")
        temp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        temp.replace(DATA_FILE)


class StateUpdate(BaseModel):
    key: str
    value: Any


class AssistantMessage(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


app = FastAPI(
    title="SkillFinder Studio API",
    description="Backend for SkillFinder Studio: persistent learning progress and a focused learning assistant.",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "PUT", "POST", "DELETE"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "SkillFinder Studio API", "timestamp": datetime.now(timezone.utc).isoformat()}


@app.get("/api/state")
def get_state():
    """Return all saved feature data so the same workspace can resume after restart."""
    saved = read_store()
    return {"state": {key: saved.get(key) for key in ALLOWED_KEYS if key in saved}, "storage": "server-json"}


@app.put("/api/state")
def update_state(payload: StateUpdate):
    if payload.key not in ALLOWED_KEYS:
        raise HTTPException(status_code=400, detail="Unknown SkillFinder state key.")
    current = read_store()
    current[payload.key] = payload.value
    current["_updated_at"] = datetime.now(timezone.utc).isoformat()
    write_store(current)
    return {"status": "saved", "key": payload.key, "updated_at": current["_updated_at"]}


@app.delete("/api/state")
def clear_state():
    write_store({})
    return {"status": "cleared"}


def assistant_answer(message: str) -> str:
    """A small, transparent knowledge assistant; no external AI service or API key."""
    text = re.sub(r"\s+", " ", message.lower()).strip()
    domains = {
        "technology": ("Technology & Development", "HTML & CSS, JavaScript, Python, problem solving, and version control", "Build a responsive personal portfolio or a small student resource website."),
        "creative": ("Creative & Design", "visual design, UI/UX, typography, creative thinking, and prototyping", "Redesign a familiar app screen and ask two people to test the result."),
        "data": ("Data & Analytics", "data analysis, SQL, statistics, data visualization, and critical thinking", "Choose a small public dataset, clean it, and present three useful findings."),
        "communication": ("Communication & Leadership", "public speaking, writing, teamwork, leadership, and presentation", "Plan a short peer-learning session and collect feedback."),
        "business": ("Business & Entrepreneurship", "entrepreneurship, marketing, strategic thinking, customer research, and financial literacy", "Create a simple business model for a campus service and validate the idea with potential users."),
        "research": ("Research & Critical Thinking", "research methods, critical evaluation, academic writing, observation, and logic", "Compare two solutions to a real student problem using reliable sources."),
    }
    keyword_map = {
        "technology": ("program", "coding", "python", "javascript", "web", "software", "developer", "html", "css"),
        "creative": ("design", "creative", "figma", "ui", "ux", "graphic", "typography"),
        "data": ("data", "sql", "analytics", "statistics", "spreadsheet", "dataset"),
        "communication": ("communication", "leadership", "speaking", "presentation", "teamwork"),
        "business": ("business", "entrepreneur", "marketing", "startup", "customer", "product"),
        "research": ("research", "critical thinking", "evidence", "investigation", "academic"),
    }
    if any(x in text for x in ("hello", "hi", "salam", "assalam")):
        return "Hello! I can help you explore SkillFinder's six skill areas, career directions, beginner projects, learning resources, and roadmap planning. What would you like to work on?"
    if any(x in text for x in ("what can you do", "help me", "your features")):
        return "I can explain the six skill domains, suggest beginner projects, outline learning steps, and help you choose a career area to explore. I use SkillFinder's built-in learning knowledge and do not connect to an external generative-AI service."
    selected = next((name for name, words in keyword_map.items() if any(word in text for word in words)), None)
    if selected:
        title, skills, project = domains[selected]
        return f"{title} is one of SkillFinder's six exploration areas. Useful skills include {skills}. A practical first project: {project} Start small, document what you learn, and improve it using feedback."
    if any(x in text for x in ("roadmap", "study plan", "where should i start", "how do i learn")):
        return "A practical learning roadmap has three stages: (1) learn the fundamentals and follow one beginner tutorial, (2) practice by building a small project, and (3) improve the project, document your decisions, and ask for feedback. Choose one skill area and track a few realistic weekly tasks."
    if any(x in text for x in ("career", "job", "profession", "role")):
        return "Explore roles such as Web Developer, Software Developer, Data Analyst, UI/UX Designer, Graphic Designer, Project Coordinator, Digital Marketer, and Research Assistant. Compare the day-to-day responsibilities, skills, and beginner projects before choosing a direction."
    if any(x in text for x in ("resource", "course", "learn online", "tutorial")):
        return "Good starting points include MDN Web Docs and freeCodeCamp for web development, Figma Learn for design, SQLBolt and Khan Academy for data, HubSpot Academy for marketing, and Google Scholar for research. Check each provider's current access and course details."
    return "I can give focused guidance on SkillFinder's six areas: Technology & Development, Creative & Design, Data & Analytics, Communication & Leadership, Business & Entrepreneurship, and Research & Critical Thinking. Ask about a skill area, career, beginner project, learning resource, or roadmap."


@app.post("/api/assistant")
def ask_assistant(payload: AssistantMessage):
    return {"reply": assistant_answer(payload.message), "mode": "built-in-knowledge"}


# Serve the original HTML/CSS/JS application from the same FastAPI process.
@app.get("/", include_in_schema=False)
def home():
    return FileResponse(ROOT / "index.html")


app.mount("/", StaticFiles(directory=ROOT, html=True), name="frontend")
