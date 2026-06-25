# AgileSeguros 
 
**Insurance portfolio management system for independent advisors**
 
> Replaces the manual Excel spreadsheet with an intelligent Kanban board that automatically prioritizes policies based on their regulatory criticality — preventing client loss due to unmanaged policy expirations.
 
---
 
## Demo
 
**[Watch project demo video](https://www.youtube.com/watch?v=9eT0JOUCrMY)**
 
> The video covers the system's main workflow, the board design, and the most relevant technical decision made during development.

![AgileSeguros Board](./screenshots/board.png)

---
 
## The Problem It Solves
 
María is an independent insurance advisor managing 280 active clients. Every week she manually filters a spreadsheet to detect expiring policies, calls clients one by one, and logs results in columns. The spreadsheet gets corrupted, duplicated, and loses context — costing her between 5 and 10 clients per month who switch to another advisor before she can renew their policy.
 
**The critical regulatory factor:** In Colombia, an expired auto insurance policy can be renewed by the same intermediary within **30 days of expiration** without losing the client's history or being treated as a new contract. After that window closes, the client enters the open market and the advisor competes against everyone. AgileSeguros keeps that time window visible at all times.
 
---
 
## Key Features
 
- **6-column Kanban board** prioritized by regulatory criticality and management status
- **Automatic prioritization** based on days elapsed since policy expiration
- **Activity log** per policy — last 3 notes visible without leaving the main screen
- **Contact attempt counter** per client
- **Quick access** to client WhatsApp and phone via popovers — no screen navigation required
- **Drag & drop** cards following the defined workflow
- **Single-screen design** — all management centralized with no additional navigation
---
 
## Board Design
 
| Column | Color | Criteria |
|--------|-------|----------|
| Maximum priority | Red | Policy expired 16–30 days ago — critical grace period |
| High priority | Orange | Policy expired 0–15 days ago |
| Expiring soon | Yellow | Active policies approaching expiration |
| In progress | Blue | Cases the advisor is actively managing |
| Renewed | Green | Successfully renewed policies |
| Lost / +30 days | Gray | Unmanaged cases or policies expired over 30 days ago |
 
---
 
## 🛠 Tech Stack
 
**Backend**
Python · FastAPI · SQLModel · SQLite · Pydantic · Pytest · HTTPX
 
**Frontend**
JavaScript · Vue.js · Tailwind CSS · Axios
 
---
 
## How to Run
 
Prerequisites: Python 3.10+, Node.js 18+
 
**Terminal 1 — Backend**
```bash
cd backend; .\venv\Scripts\activate; pip install -r requirements.txt; uvicorn app.main:app --reload
```
 
**Terminal 2 — Frontend**
```bash
cd frontend; npm install; npm run dev
```
 
App available at `http://localhost:5173`
API documentation (Swagger UI) at `http://localhost:8000/docs`
 
**Terminal 3 — Tests (optional, with venv active)**
```bash
cd backend; .\venv\Scripts\activate; $env:PYTHONPATH='.'; python -m pytest tests/test_tablero.py
```
 
> Exact backend dependencies are listed in `backend/requirements.txt`. Pinned versions ensure compatibility between `fastapi==0.115.0`, `sqlmodel==0.0.38`, `pydantic==2.13.4` and `pytest==9.0.3`.
 
---
 
## Architecture & Technical Decisions
 
### API REST with FastAPI
FastAPI was chosen over Flask or Django REST for its automatic validation via Pydantic, built-in Swagger documentation without extra configuration, and native support for modern Python type hints. For this project's scope, the learning curve is justified by the productivity it delivers.
 
### Single-screen design
All popovers (notes, phone, WhatsApp) render over the main screen without navigation. This directly addresses María's workflow: during an active call with a client, she needs to access their information and log a note without losing the context of the full board.
 
### SQLite as persistence
Allows the system to run entirely locally with no external dependencies, no Docker, and no credentials. For a single-advisor use case this is sufficient. A migration to PostgreSQL in a multi-user scenario would require minimal changes thanks to the SQLModel ORM.
 
### Manual status takes priority over automatic calculation
When a policy has a status manually assigned by the advisor (`in_progress`, `renewed`, `lost`), that status takes priority over the date-based calculation. This prevents the system from automatically reclassifying a card the advisor is actively managing.
 
### 5 clean REST endpoints
The API was designed to avoid redundant operations. Each endpoint has a single responsibility and correctly applies HTTP verbs (GET, POST, PUT, PATCH, DELETE). The main `/api/v1/tablero` endpoint resolves all classification logic in a single JOIN query to minimize server requests.
 
---
 
## What Was Left Out and Why
 
**Authentication:** For a local single-advisor system, authentication adds complexity without immediate value. In production it would be the first component to add.
 
**Policy-type-specific rules:** The data model supports multiple insurance types, but the 30-day grace period logic was applied uniformly across all types as a simplifying assumption. In production, each type would have its own regulatory rule.
 
**Payment gateway / renewal confirmation:** Out of scope. The system records renewal as an advisor action, not as payment confirmation.
 
**Docker:** Explicitly excluded by project requirement to keep setup simple and local.
 
---
 
## If This Were Going to Production
 
1. **Authentication & multi-user support** — JWT + roles (advisor / agency admin)
2. **PostgreSQL** — to support multiple advisors with large portfolios
3. **Automated notifications** — email or WhatsApp alerts when a policy enters the critical zone
4. **Insurer API integration** — automatic renewal confirmation
5. **Reporting module** — retention rate, policies lost per period, advisor performance metrics
---
 
## Time Invested
 
Approximately **30 hours** spread across Saturday May 30 to Thursday June 4: problem analysis and spec writing, paper design and Figma mockups, documentation research, backend and frontend implementation, bug fixing, and automated test implementation and correction.
 
---
 
## Author
 
**Carlos Andrés Arteaga**
[LinkedIn](https://www.linkedin.com/in/carlos-andres-arteaga) · [GitHub](https://github.com/arteagagarcia7)