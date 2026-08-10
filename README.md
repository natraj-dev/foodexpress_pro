# FoodExpress Pro

Full-stack online food delivery & restaurant management platform.
**Backend:** FastAPI + SQLAlchemy + MySQL/SQLite + JWT.
**Frontend:** React (Vite) + Tailwind CSS + Chart.js.
**AI:** Local Ollama (no third-party AI API) powers the recommendation engine and support chatbot.

## 1. Backend setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt --break-system-packages   # omit the flag on Windows/most systems

cp .env.example .env
# Edit .env:
#  - DATABASE_URL: point at your MySQL instance, or leave the SQLite default for a zero-setup trial
#  - SECRET_KEY: set a real random secret
#  - OLLAMA_BASE_URL / OLLAMA_MODEL: point at your local Ollama install (see step 3)

uvicorn app.main:app --reload --port 8000
```

The app auto-creates all tables on first boot and seeds a default admin account:
`admin@foodexpresspro.com` / `Admin@12345` — **change this immediately outside local dev.**

API docs: http://localhost:8000/api/docs

## 2. Frontend setup

```bash
cd frontend
npm install
cp .env.example .env   # defaults already point at the backend via the Vite dev proxy
npm run dev
```

App: http://localhost:5173

## 3. Ollama (AI Recommendations + AI Support Chatbot)

```bash
# Install from https://ollama.com, then:
ollama pull llama3
ollama serve
```

If Ollama isn't running, the AI endpoints degrade gracefully (the app keeps working; AI notes/replies
are simply omitted / replaced with a fallback message) rather than failing the request.

## 4. MySQL (production target)

```sql
CREATE DATABASE foodexpress_pro CHARACTER SET utf8mb4;
CREATE USER 'foodexpress_user'@'%' IDENTIFIED BY 'foodexpress_pass';
GRANT ALL PRIVILEGES ON foodexpress_pro.* TO 'foodexpress_user'@'%';
```
Then set `DATABASE_URL=mysql+pymysql://foodexpress_user:foodexpress_pass@localhost:3306/foodexpress_pro` in `backend/.env`.

## Project layout

```
backend/app/
  models/       SQLAlchemy models -- one file per domain, matching every table in the spec
  schemas/      Pydantic request/response schemas
  api/v1/endpoints/   One router per module (auth, restaurants, menu, orders, kitchen, delivery,
                       payments, wallet, coupons, reviews, notifications, chat, ai, dashboards,
                       admin, reports, refunds, audit_logs, analytics, settings, uploads...)
  services/     Business logic: pricing/coupons, notifications, audit log, Ollama client,
                report export (CSV/Excel/PDF), platform settings
frontend/src/
  api/endpoints.js         Every backend call, grouped by module
  context/                 Auth, Cart, Restaurant (owner's active restaurant), Toast
  components/ui/           Design system (Button, Card, Modal, TicketRail, ...)
  pages/{auth,customer,restaurant,delivery,admin}/   One folder per role
```

## Roles

Register as **Customer**, **Restaurant Owner**, or **Delivery Partner** from the sign-up page.
Admin accounts are not self-registrable — use the seeded admin account above, or promote a user
directly in the database.

## Phase 2 — Modules 31-50

Everything from the Phase 2 brief is implemented and integrated with Phase 1, not bolted on:

- **Scheduled & recurring orders, birthday coupons, marketing campaign dispatch, nightly AI demand
  forecasts** run on an in-process **APScheduler** background job (pure Python — no Redis/Celery
  needed). It starts automatically with the API server; see `app/services/scheduler_service.py`.
- **Smart delivery assignment** auto-picks the nearest, load-balanced, verified partner the moment
  a kitchen marks an order ready — see `app/services/assignment_service.py`. Admins can force a
  reassignment from a delivery's detail if a partner goes unresponsive.
- **Route optimization** runs a real nearest-neighbor solver over a partner's actual active
  deliveries, with a time-of-day speed multiplier standing in for live traffic data (documented
  simplification — no paid traffic API in scope). See `app/services/route_service.py`.
- **AI demand prediction** aggregates real historical orders by weekday/hour; Ollama only narrates
  the resulting numbers in plain English, it never invents the forecast. See
  `app/services/forecast_service.py`.
- **Delivery completion confirmation (OTP)**: customers can optionally generate a 4-digit code from
  the order tracking page; if one exists, the rider must enter it to mark the delivery complete.
- **Group ordering**: a host creates a group order and shares a join code; each member builds their
  own selection; the host locks it and pays for the combined total.
- **Membership plans** (Silver/Gold/Platinum) are seeded automatically on first run and their
  discount/free-delivery perks are applied automatically at checkout, alongside coupons.
- **Referral program**: every customer gets a referral code at signup; both sides are credited to
  their wallet the moment the referred customer completes their first order.
- **Platform monitoring**: a lightweight middleware records request latency/error rate in memory
  (`/admin/monitoring`), and a manual backup endpoint exports core tables to a timestamped JSON file
  under `backend/app/static/backups/`.

All new tables (`Scheduled_Orders`, `Group_Orders`, `Group_Order_Members`, `Table_Reservations`,
`Staff`, `Staff_Attendance`, `Membership_Plans`, `Customer_Memberships`, `Complaints`,
`Support_Tickets`, `Marketing_Campaigns`, `Delivery_Earnings`, `Route_History`,
`Demand_Predictions`, `Platform_Monitoring`, plus a few supporting tables like
`Ingredient_Batches` and `Delivery_Events`) are created automatically alongside the Phase 1 schema
— no separate migration step needed for a fresh database.
