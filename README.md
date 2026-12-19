<<<<<<< HEAD
# হিসাবখাতা (HisabKhata) — PS-02: Digital Khata for Neighbourhood Retail

> হিসাবখাতায় স্বাগতম! আপনার প্রতিদিনের হিসাব, এখন আরও সহজ।
> The app UI is in Bengali, built for para (neighbourhood) shops.

A memory-first khata for a neighbourhood shop. It turns WhatsApp-style customer messages into orders, records partial payments, tracks exact balances, and prepares a daily delivery/collection list. Demo data only.

## Why Geniffy is in the core flow

Geniffy is the source of customer history used to interpret repeat orders. SQLite is the source of truth for exact money and transaction rows.

- `memory.py`: creates a stable, isolated Geniffy space for each shop/customer pair; `recall()` calls `briefing(cue=...)`; `remember()` saves confirmed order/payment facts and waits for Geniffy's source learning; `what_i_remember()` exposes the customer context; `forget()` erases that customer's memory.
- `app.py` `/order`: calls Geniffy `briefing()` **before** parsing the message. For a repeat-order phrase, the previous structured order is extracted from the Geniffy briefing. If Geniffy does not return a usable prior order, the app does not silently substitute SQLite history.
- `app.py` `/payment`: records a confirmed payment in SQLite and saves the payment outcome to Geniffy.
- `ledger.py`: keeps exact order totals, payments, outstanding balances, deliveries and promises in SQLite.

## Run locally

Python 3.10+ is recommended.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env  # Windows PowerShell: Copy-Item .env.example .env
# Add your own GENIFFY_API_KEY to .env; never commit .env
uvicorn app:app --reload
```

Open <http://localhost:8000>. The app loads `.env` through `python-dotenv`.

## Demo flow

1. In a fresh demo customer space, place `20 kg atta` and enter `450` as payment received. The ledger records a ₹900 order, ₹450 payment and ₹450 due; Geniffy receives the confirmed structured order.
2. Wait for the Geniffy sync confirmation. Start a fresh browser/server session (the memory is remote, not browser state).
3. Send `same as last week, plus 2 kg atta`. The order parser uses the structured previous order recalled from Geniffy and produces 22 kg atta. If Geniffy cannot recall it, no repeat order is created.
4. Show **What do you remember?**, the updated balance, and the reminder draft.
5. Use **Forget me** to erase that customer's Geniffy space.

Synthetic catalogue prices: atta ₹45/kg, rice ₹60/kg, dal ₹120/kg, sugar ₹42/kg and oil ₹150/litre. Replace these with shop-specific test prices before a real demo.

## Tests

```bash
pytest -q
```

The Geniffy round-trip test is skipped unless `GENIFFY_API_KEY` is configured. It writes only to a `test` space and erases that space afterward.

## Buildathon submission notes

- Required: public source repository, working demo, README, 3-minute save/return/retrieve/continue video, developer feedback form, and proof that the coding agent was connected to Geniffy over MCP while building.
- Add the actual MCP connection screenshot/clip and feedback-form completion evidence before submission; this repository does not claim those steps have already happened.
- If any project code existed before the online build period (12–19 Dec 2026), disclose the pre-existing parts here and explain what was newly built during the event.
- Use only synthetic or consented data. Do not commit API keys, `.env`, database files, or real customer records.

## Environment variables

See `.env.example`. `GENIFFY_API_KEY` is required for the memory-first flow. `SHOP_ID` identifies the shop deployment. `ANTHROPIC_API_KEY` is currently optional/reserved; the current demo parser uses the recalled structured Geniffy memory and a small catalogue parser.
=======
# HisabKhata
>>>>>>> b602a91ba8fa044f3ce571a1647b886dee51c208
