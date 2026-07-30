# AIVOA Copilot — AI-Powered Customer Complaint Management System

A pharmaceutical-manufacturing QMS complaint intake tool. The left panel ("Log Customer
Complaint") is **read-only** — it can only ever be filled by the AIVOA Copilot on the right,
via natural language, never by typing directly into the form.

Built to spec:
- **Log Complaint Tool** — free-text / pasted-email prompt → structured form + AI risk assessment
- **Edit Complaint Tool** — natural-language corrections → patches only the mentioned fields,
  preserves everything else (form *and* risk assessment) exactly
- **Document Extraction Tool** — upload a PDF or email → same extraction + risk-assessment pipeline
- All three are always further editable by natural language afterwards

## Stack

| Layer | Tech |
|---|---|
| Frontend | React 19 + Vite (plain CSS, no UI framework) |
| Backend | FastAPI |
| Agent orchestration | LangGraph (`StateGraph` with conditional routing) |
| LLM | Google Gemini (`google-genai` SDK), structured JSON output via `response_schema` |
| PDF parsing | pypdf |

Everything runs **locally** on your machine (frontend dev server + Python backend). The only
thing that leaves your machine is the LLM call itself, which goes to Google's Gemini API — a
good fit given a laptop GPU (e.g. RTX 4050) never has to load a model.

## How the agent is wired (`backend/app/graph.py`)

```
                                   ┌──────────────────┐
                     has document  │ document_extract │──┐
                 ┌────────────────▶└──────────────────┘  │
   START ────────┤                                        │
                 │   no document   ┌─────────────────┐    │
                 └────────────────▶│ classify_intent │     │
                                   └────────┬────────┘    │
                                            │              │
                       ┌────────────────────┼───────────┐  │
                       ▼                    ▼           ▼  │
                ┌─────────────┐     ┌──────────────┐  ┌─────────────┐
                │ extract_new │     │ edit_fields  │  │general_chat │
                └──────┬──────┘     └──────┬───────┘  └──────┬──────┘
                       │                   │                 │
                       └───────────────────┴────────┬────────┘
                                                     ▼
                                                    END
```

**Key design decision (edit tool):** the LLM is never asked to repeat the whole form back —
that invites subtle rewording of fields the user didn't mention. Instead the `edit_fields` node
asks for a *patch* (same shape as the form, but every untouched field is `null`, meaning "leave
as-is"). The backend merges that patch onto the current state in plain Python. This is what
guarantees the "preserve all other complaint information" requirement holds exactly, not just
approximately.

## 1. Backend setup

```bash
cd backend
python3 -m venv .venv

# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```

Edit `backend/.env` and paste in your key:

```
GEMINI_API_KEY=your-real-key-here
```

(Free key from https://aistudio.google.com/apikey if you don't already have one handy.)

Run it:

```bash
uvicorn app.main:app --reload --port 8000
```

Check it's alive: open http://localhost:8000/api/health → `{"status": "ok"}`

## 2. Frontend setup

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the URL it prints (default http://localhost:5173).

If you ever run the backend on a different host/port, copy `frontend/.env.example` to
`frontend/.env` and set `VITE_API_BASE_URL` accordingly.

## 3. Demo walkthrough

### Tool 1 — Log Complaint (chat → new complaint)
Paste into the chat box:

> Apollo Pharmacy reported discolored capsules in Amoxicillin Capsules 500 mg. Batch number
> AMX240602. Manufacturing date March 2026. Expiry date February 2028. Please log this complaint.

The form populates on the left (Complaint Source, Customer Name, Product Name/Strength, Batch,
dates...), the status badge flips from "Pending Triage" to "Ready to Commit", and the AI Copilot
Risk Assessment box fills in with a reasoned severity / next action / root-cause hypothesis.

### Tool 2 — Edit Complaint (natural-language correction)
Follow up with:

> ah sorry the batch number is BMX240602 and affected quantity is 48 capsules

Only `Batch / Lot Number` and `Affected Quantity` change (briefly highlighted green) — every
other field, including the risk assessment, stays exactly as it was.

### Tool 3 — Document Extraction (upload)
Click the paperclip and upload `backend/sample_data/sample_complaint_zenith.pdf` (a realistic
complaint intake report for a Metformin Hydrochloride API foreign-matter contamination, generated
for this demo — see `generate_sample_pdf.py` if you want to regenerate or tweak it). A
`sample_complaint_email.txt` is also included if you'd rather demo a plain-text/email upload.

The AI extracts product/batch/customer details straight from the document and runs the risk
assessment, same as the chat flow. You can then correct it the same way as Tool 2, e.g.:

> ah sorry the batch number is CHG260712A and affected quantity is 50 kg 2 HDPE drums

### Committing
Once the badge reads "Ready to Commit", the button at the bottom of the form becomes active.
Clicking it appends the record to a local JSON ledger (`backend/sample_data/qms_ledger.json`,
created on first commit) and resets the form for the next complaint.

## Project structure

```
backend/
  app/
    main.py         FastAPI app (/api/chat, /api/upload, /api/commit, /api/ledger)
    graph.py         LangGraph StateGraph + node functions
    prompts.py       System prompts for each node
    schemas.py       Pydantic models (form, risk assessment, patches, API I/O)
    llm.py           google-genai client wrapper (structured + plain text generation)
    pdf_utils.py     PDF → text extraction
    config.py        Env var loading
  sample_data/
    generate_sample_pdf.py
    sample_complaint_zenith.pdf
    sample_complaint_email.txt
  requirements.txt
  .env.example

frontend/
  src/
    App.jsx                     top-level state + orchestration
    api.js                      fetch wrappers for the 3 backend endpoints
    constants.js                form field layout config
    components/
      ComplaintForm.jsx          left panel (read-only, AI-populated)
      CopilotChat.jsx            right panel (chat + upload)
      StatusBadge.jsx
    app-layout.css / index.css
  package.json
```

## Swapping the model later

`backend/.env` → `GEMINI_MODEL` (default `gemini-2.5-flash`). Any current Gemini model id that
supports `response_schema` structured output will work — no code changes needed. If a model id
ever stops resolving, check https://ai.google.dev/gemini-api/docs/models for current options.

## Troubleshooting

- **"GEMINI_API_KEY is not set"** → you haven't created `backend/.env` from `.env.example`, or
  it's not in the `backend/` folder the server was started from.
- **CORS errors in the browser console** → make sure `CORS_ORIGINS` in `backend/.env` includes
  the exact origin Vite printed (default `http://localhost:5173`).
- **Upload returns 422** → the file had no extractable text (e.g. a scanned image PDF with no
  text layer). Use the provided sample PDF/email, or a text-based PDF.
- **Frontend can't reach backend** → confirm the backend terminal shows `Uvicorn running on
  http://127.0.0.1:8000` and that `frontend/.env`'s `VITE_API_BASE_URL` (if you created one)
  points at the same host/port.
