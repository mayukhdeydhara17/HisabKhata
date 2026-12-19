<p align="center">
  <img src="https://www.buildathon.studio1hq.com/brand-kit/readme-banner.jpg" alt="Buildathon 2026 by Studio1" width="100%" />
</p>

<h1 align="center">HisabKhata — হিসাবখাতা</h1>

<p align="center">An AI-assisted digital khata for neighbourhood shops to record orders, track customer dues and recall customer history.</p>

<p align="center">
  <img src="https://img.shields.io/badge/Buildathon-2026-2f8cff?style=flat-square" alt="Buildathon 2026" />
  <img src="https://img.shields.io/badge/Memory-Geniffy-17b26a?style=flat-square" alt="Built with Geniffy" />
  <img src="https://img.shields.io/badge/Backend-FastAPI-009688?style=flat-square" alt="FastAPI" />
</p>

<p align="center">
  <a href="#demo">Demo</a> · <a href="#the-problem">Problem</a> · <a href="#how-geniffy-is-used">Geniffy</a> · <a href="#run-it-locally">Run it</a> · <a href="#team">Team</a>
</p>

---

## Demo

| Resource | Link |
| --- | --- |
| Live app | https://hisabkhata-p6i6.onrender.com/ |
| GitHub repository | https://github.com/mayukhdeydhara17/HisabKhata |
| Video (3 minutes) | [Watch the HisabKhata demo](https://drive.google.com/file/d/1L3Ted2TM-tQ8WS7lCk7n6wl_1ZR9DbU4/view?usp=drive_link) |
| Slides (PDF) | Add the presentation PDF link here, if required |
| Problem statement | Add the official Buildathon problem statement ID/title here |

## The problem

Neighbourhood shopkeepers often manage customer orders, informal credit and partial payments through handwritten khata notebooks or scattered messages. These records can be difficult to search and maintain, especially when a shopkeeper needs to recall a customer's earlier order or outstanding balance.

## What we built

HisabKhata is a Bengali-first digital bookkeeping demo with an English interface and a traditional Bengali khata identity. It helps a shopkeeper:

- Record an order using a simple natural-language customer message, such as `3 kg rice`.
- Record customer payments and view the amount currently due.
- Review the day's deliveries and collections and generate a customer payment reminder.
- Save and retrieve customer-related context using Geniffy memory.

The application is designed around familiar neighbourhood-shop workflows rather than a complex accounting interface.

## How Geniffy is used

Geniffy provides the customer-memory layer in HisabKhata. The application uses it to save relevant facts after an order is processed and to retrieve remembered customer context when the shopkeeper asks what the system remembers.

| Step | What happens | Code |
| --- | --- | --- |
| Save | After an order is confirmed, the app attempts to save customer/order facts and the resulting ledger context to Geniffy. | [`memory.py`](memory.py), [`app.py`](app.py) |
| Return | The shopkeeper can continue using the application and later request information about a customer. | [`app.py`](app.py), [`static/index.html`](static/index.html) |
| Retrieve | The backend requests saved customer context from Geniffy and returns the available memories to the interface. | [`memory.py`](memory.py), [`app.py`](app.py) |
| Continue | Retrieved context can help the shopkeeper recall previous orders and customer history while continuing the bookkeeping workflow. | [`static/index.html`](static/index.html) |

**Memory and data notes**

- The current demo uses a shop identifier configured through `SHOP_ID`; the code defaults to `sharma_stores`.
- Geniffy is used for supplementary customer memory. SQLite is the application's transaction-record store.
- Use synthetic or explicitly consented demo data only.
- The current implementation is a single-shop demo, not a production-ready multi-tenant service.
- A customer-forget endpoint exists. Verify its behaviour and the corresponding Geniffy deletion flow before relying on it for production privacy requirements.

## Impact

HisabKhata brings order entry, payment recording, daily summaries, reminders and customer memory into one small-shop workflow. Its aim is to reduce dependence on paper-based lookup and make customer history easier to retrieve.

No measured time-saving or accuracy figures are claimed at this stage. Add metrics only after proper user testing.

## How it works

1. The shopkeeper enters a customer name and a natural-language order message in the web interface.
2. The FastAPI backend processes the request and uses the order and ledger modules to calculate and store the transaction.
3. The backend attempts to save relevant customer context through Geniffy.
4. The shopkeeper can record payments, view the daily summary, generate reminders and request remembered customer information.

**Architecture overview**

```text
Shopkeeper
    |
    v
Web interface (static/index.html)
    |
    v
FastAPI application (app.py)
    |
    +------> Order parsing (orders.py)
    |
    +------> Ledger storage (ledger.py / SQLite)
    |
    +------> Customer memory (memory.py / Geniffy)
```

## Project structure

```text
HisabKhata/
├── app.py                         # FastAPI application and API routes
├── ledger.py                      # SQLite ledger operations
├── memory.py                      # Geniffy customer-memory integration
├── orders.py                      # Natural-language order parsing
├── static/
│   └── index.html                 # Web interface
├── supabase/
│   └── migrations/
│       └── 001_initial_schema.sql # Prepared database schema migration
├── tests/
│   ├── test_geniffy.py
│   ├── test_ledger.py
│   └── test_order_parser.py
├── requirements.txt
├── .env.example
├── .gitignore
├── DEPLOYMENT_NOTES.md
└── README.md
```

## Run it locally

### Requirements

- Python 3.10 or later
- pip
- A Geniffy API key for customer-memory features

### Setup

```bash
git clone https://github.com/mayukhdeydhara17/HisabKhata.git
cd HisabKhata
python -m venv .venv
```

Activate the virtual environment:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Create a `.env` file in the project root using `.env.example` as a reference. Add your own secret values locally:

```env
GENIFFY_API_KEY=your_geniffy_api_key
SHOP_ID=your_shop_id
```

Do not commit `.env` or share API keys in screenshots, recordings or public repositories.

Start the application:

```bash
uvicorn app:app --reload
```

Open http://127.0.0.1:8000 in your browser. API documentation is available at http://127.0.0.1:8000/docs.

## Tech stack

| Layer | Choice |
| --- | --- |
| Frontend | HTML, CSS and JavaScript |
| Backend | Python, FastAPI and Uvicorn |
| Ledger storage | SQLite |
| Customer memory | Geniffy |
| Deployment | Render |
| Source control | Git and GitHub |

## Team

| Name | Role | GitHub |
| --- | --- | --- |
| Mayukh Dey Dhara | Project development | [mayukhdeydhara17](https://github.com/mayukhdeydhara17) |
| Neevv Khillan | Team member | Add GitHub profile link, if available |

## Current limitations

- The deployed application is a single-shop demonstration, not a secure multi-shop SaaS product.
- SQLite data on a free Render instance may not be durable across restarts or redeployments unless persistent storage is configured.
- The displayed ledger balance needs further reconciliation and testing before the application is used for real financial records.
- Authentication, tenant isolation, production-grade backups and other deployment hardening are not complete.
- The Supabase migration file is present in the repository, but the current application code uses SQLite and does not yet use Supabase as its active data store.

## Submission checklist

- [ ] Add the final 3-minute demo video link above.
- [ ] Add the presentation PDF link, if required.
- [ ] Add the official problem statement ID/title.
- [ ] Submit the developer feedback form.
- [ ] Include the required proof of the Geniffy/MCP workflow, if requested by the organisers.
- [ ] Confirm that `.env` and all API keys are excluded from the public repository.

---

<p align="center">Built for Buildathon 2026 by Studio1 · Memory by <a href="https://geniffy.com">Geniffy</a></p>
