# SkillFinder Studio

**Discover your skills. Explore your options. Build your next step.**

SkillFinder Studio is a complete, responsive skill-discovery and career-exploration website. The original design and all ten learning modules are retained, with a Python + FastAPI backend added for server-side progress persistence and the built-in learning assistant.

## Technology (only the requested stack)

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Backend | Python + FastAPI |
| Persistence | JSON file handled by Python's standard library |

No React, Node.js, PHP, separate database server, or external AI API is required.

## Run the complete website

1. Extract the ZIP.
2. Open the extracted `SkillFinder_Studio` folder in VS Code.
3. Open a terminal in that folder.
4. Install the two Python dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Start the website and backend together:

   ```bash
   uvicorn main:app --reload
   ```

6. Open **http://127.0.0.1:8000**.

Do not open `index.html` directly when you want backend features. Use the URL above so the frontend can connect to FastAPI.

## Included modules

1. **Overview Dashboard** — clear starting point, progress overview, and quick actions.
2. **Skill Assessment** — Quick (10), Standard (20), and Deep Exploration (35) modes; randomized questions, previous/next navigation, answer editing, and result reports.
3. **Skills Library** — six skill domains, searchable/filterable skills, levels, and project ideas.
4. **Career Explorer** — career directory with responsibilities, useful skills, beginner paths, and projects.
5. **Learning Resources** — curated learning links with category filters and search.
6. **My Learning Roadmap** — three learning stages and completion tracking.
7. **Daily Challenge** — daily practice challenge and completion tracking.
8. **Assessment History** — saved reports and review.
9. **SkillFinder Assistant** — built-in, domain-focused guidance for skills, careers, projects, and learning plans.
10. **Settings** — clear chat and reset workspace data.

## Backend capabilities

- FastAPI serves the website and API from one process.
- `/api/health` reports service status.
- `/api/state` loads saved workspace data.
- `PUT /api/state` persists assessment history, roadmap progress, chat, daily challenge history, and preferences.
- `DELETE /api/state` clears saved workspace data.
- `/api/assistant` provides focused answers from the included SkillFinder knowledge base.
- Data is saved in `data/skillfinder_data.json`; the file is created automatically.
- Existing browser LocalStorage is retained as a local fallback and is migrated to the server on first connection.

## API documentation

After starting the server, open **http://127.0.0.1:8000/docs** for interactive FastAPI documentation.

## Project structure

```text
SkillFinder_Studio/
├── main.py
├── requirements.txt
├── index.html
├── style.css
├── script.js
├── README.md
└── data/
    └── skillfinder_data.json   # created automatically after first save
```

## Important notes

- This is a single-workspace local application. It does not include accounts, a separate admin dashboard, or multi-user access because those were not part of the requested scope.
- The built-in assistant is a focused knowledge assistant, not a generative AI chatbot and does not require an API key.
- Assessment results are self-reflection indicators, not a validated psychological aptitude test or a prediction of employment outcomes.
- For a private local demo, run the server on your own computer. Do not expose the unauthenticated local workspace API publicly without adding authentication and access controls.
- Learning links lead to external providers; their availability and terms may change.

## Verification

The delivered project is checked for Python syntax, JavaScript syntax, FastAPI health/state/assistant endpoints, and ZIP integrity. Run the app locally and test the interactive pages in your target browser before presenting it.
