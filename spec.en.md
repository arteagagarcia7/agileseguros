# Spec — AgileSeguros
 
## How I Understood the Problem
 
María is an independent insurance advisor managing 280 active clients. Her current workflow relies on a spreadsheet she manually filters every week to identify expiring policies. The system fails at three specific points:
 
1. **Data corruption and duplication** — the spreadsheet is fragile and has no version control
2. **Loss of context** — there is no structured record of what was offered to each client or how many times contact was attempted
3. **Client loss** — between 5 and 10 clients per month switch to another advisor because María doesn't catch the expiration in time
The regulatory factor makes this more critical: in Colombia, there is a 30-day window after an auto insurance policy expires during which the same intermediary can renew it without it being treated as a new contract. Once that window closes, the client enters the open market and the advisor loses the competitive advantage of the client's history. This makes every day within that window a business resource with decreasing value.
 
The problem is not just about organization — it's about visibility and time.
 
---
 
## What I Decided to Build
 
A portfolio management board inspired by Kanban, with a single main screen, that automatically classifies each policy by regulatory criticality and allows the advisor to log actions without leaving that screen.
 
**Built:**
- Board with 6 columns prioritized by status and days elapsed since expiration
- Automatic priority system based on expiration date vs. current date
- Activity log per policy (notes with date and time)
- Contact attempt counter per client
- Popovers for WhatsApp, phone, and notes — no screen navigation required
- Drag & drop cards following the defined workflow
- REST API with 5 clean endpoints and Swagger documentation
- Automated tests covering the most critical business cases
**Not built:**
- Authentication — for a local single-advisor system it adds complexity without immediate value at this scope
- Differentiated rules per policy type — the 30-day grace period was applied uniformly across all types as a simplifying assumption
- Payment confirmation / insurer integration — out of technical scope
- Docker — explicitly excluded by project requirement
---
 
## Assumptions
 
1. **The 30-day grace window applies to all policy types**, not just auto. The brief specifies the regulatory context for auto policies, but the same rule was applied to home, life, and other types as a simplification.
2. **The first business day of the week** (Monday, or Tuesday if Monday is a holiday) is when the advisor reviews and prioritizes cases. The system always shows the current state, but the workflow assumes that weekly cadence.
3. **Single advisor per installation** — multi-user is not contemplated. The system runs locally for one advisor.
4. **Manual status takes priority over automatic calculation** — if the advisor marked a policy as "in progress", the system does not reclassify it automatically even as days change. The advisor has full control over the management status.
5. **Policies expired over 30 days automatically appear in the gray column** if no manual status has been assigned, reflecting that the regulatory window has closed.
---
 
## Main System Flow
 
```
Policy with no management status
       │
       ▼
Days since expiration?
       │
       ├── Still active (days > 0 until expiration) ────► Yellow column
       ├── Expired 0–15 days ago ───────────────────────► Orange column (high priority)
       ├── Expired 16–30 days ago ──────────────────────► Red column (maximum priority)
       └── Expired 30+ days ago ────────────────────────► Gray column (window closed)
 
Advisor moves card to "In Progress"
       │
       ▼
Blue column — advisor logs notes, adds contact attempts, awaits client response
       │
       ├── Client renews ───────────────────────────────► Green column 
       └── No agreement reached ────────────────────────► Gray column 
```
 
---
 
## Data Model
 
### Clients
| Field | Type | Constraint |
|-------|------|------------|
| id | INTEGER | PK, autoincrement |
| nombre | TEXT | NOT NULL |
| celular | TEXT | NOT NULL |
| whatsapp | TEXT | NOT NULL |
| correo | TEXT | optional |
 
### Policies
| Field | Type | Constraint |
|-------|------|------------|
| id | INTEGER | PK, autoincrement |
| id_cliente | INTEGER | FK → Clients |
| aseguradora | TEXT | NOT NULL |
| tipo_seguro | TEXT | NOT NULL |
| placa_vehiculo | TEXT | NOT NULL |
| marca_vehiculo | TEXT | NOT NULL |
| color_vehiculo | TEXT | NOT NULL |
| fecha_expiracion | DATE | NOT NULL |
| estado_poliza | TEXT | DEFAULT 'sin_gestion' |
| numero_contactos | INTEGER | DEFAULT 0 |
 
**Valid states:** `sin_gestion` · `en_seguimiento` · `renovada` · `perdida`
 
When `estado_poliza = 'sin_gestion'`, the board column is determined by calculation over `fecha_expiracion`. Any other state takes priority over that calculation.
 
### Activity Log
| Field | Type | Constraint |
|-------|------|------------|
| id | INTEGER | PK, autoincrement |
| id_poliza | INTEGER | FK → Policies |
| fecha_creada | DATETIME | NOT NULL |
| nota | TEXT | NOT NULL |
 
**Relationships:** Clients 1:N Policies · Policies 1:N Activity Log
 
---
 
## Endpoints
 
| Method | Route | Description |
|--------|-------|-------------|
| GET | `/api/v1/tablero` | Returns all policies classified by column using a client JOIN |
| PUT | `/api/v1/polizas/{id}/Estado_Poliza` | Updates a policy status (column movement) |
| POST | `/api/v1/polizas/{id}/bitacoras` | Adds a note to the policy activity log |
| DELETE | `/api/v1/bitacoras/{id}` | Deletes a note from the activity log |
| PATCH | `/api/v1/polizas/{id}/Numero_contactos` | Increments the contact attempt counter by 1 |
 
The `/api/v1/tablero` endpoint resolves all classification logic in a single JOIN query. A single heavier request was prioritized over multiple lighter ones, sacrificing some granularity in exchange for frontend simplicity and eliminating request waterfalls.
 
---
 
## Trade-offs Considered
 
**Local persistence vs. cloud:** SQLite was chosen to meet the requirement of no Docker and no external credentials. The SQLModel ORM allows migration to PostgreSQL with minimal changes if the system scales to multi-user.
 
**One heavy request vs. multiple light requests:** The board endpoint performs a JOIN and returns everything in a single call. This makes the payload larger but eliminates request waterfalls on the frontend and simplifies client-side state management.
 
**Manual status vs. automatic calculation:** Giving priority to manual status over date calculation protects the advisor's work — if they are actively managing a case, the system won't reclassify it without their intervention. The trade-off is that a policy can remain "in progress" indefinitely if the advisor doesn't close it.
 
**No authentication:** Reduces setup complexity and allows the system to run with 2 commands. The trade-off is that anyone with access to the machine can view and modify the portfolio. Acceptable for local individual use, unacceptable in a multi-user production environment.
 
**Client data is never deleted:** When a card is moved to the gray column (lost), the client and their policy remain in the database with an updated status. This preserves history and enables future commercial proposals. The trade-off is that the database grows with inactive records that require periodic cleanup over time.