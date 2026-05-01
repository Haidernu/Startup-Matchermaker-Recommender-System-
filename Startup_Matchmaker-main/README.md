
# 🧠 Startup Matchmaker — Investor Recommender System

Match startups with the most relevant investors using a hybrid recommendation engine. The system preprocesses startup/investor profiles, encodes features, and serves recommendations via a simple API consumed by a React frontend.

---

## 🚀 Features

- ✅ React + Vite frontend with selectable filters
- ✅ Flask API with CORS
- ✅ Content-based recommendations using encoded features
- ✅ Collaborative recommendations using historical interactions
- ✅ Hybrid scoring with adjustable weights
- ✅ Validated inputs and consistent JSON responses

---

## 🧰 Tech Stack

- **Backend**: Python, Flask, Flask-CORS, Marshmallow, scikit-learn, NumPy, pandas
- **Frontend**: React, Vite, Tailwind CSS
- **Data**: JSON/CSV files under `app/data/`

---

## 📁 Project Structure

```
.
├── app/
│   ├── api.py                      # Flask API routes
│   ├── recommender_engine.py       # Content/Collaborative/Hybrid logic
│   ├── schemas.py                  # Marshmallow schemas and preprocessing hook
│   ├── utils.py                    # Full preprocessing and encoding
│   ├── preprocess.py               # Data preprocessing scripts (offline)
│   ├── recommender_with_evaluation.py
│   └── data/
│       ├── preprocessed_investors.json
│       ├── preprocessed_startups.json
│       ├── interactions.json
│       ├── labels.json             # Dropdown options for UI
│       └── old/ ...                # Legacy artifacts
├── frontend/
│   ├── src/App.jsx                 # Main React app
│   ├── src/components/Modal.jsx
│   └── public/dropdown_options.json
└── README.md
```

---

## 🔒 Secure your ElevenLabs API key (.env/.env.local)

Never expose your ElevenLabs API key in the browser. Store it server-side and call ElevenLabs from the backend. The frontend should only call your backend endpoint.

### 1) Backend: store key in environment and proxy the request

1. Create a `.env` file at the project root or export an environment variable:
```bash
# .env (not committed)
ELEVENLABS_API_KEY=sk_your_secret_key_here
ELEVENLABS_AGENT_ID=your_agent_id_here
```

2. Load it in Flask (install dotenv once):
```bash
pip install python-dotenv requests
```

3. In `app/api.py`, load the env and add a proxy route (example):
```python
from dotenv import load_dotenv
import requests
load_dotenv()

ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")

@api.route("/tts", methods=["POST"])
def text_to_speech():
    data = request.get_json(force=True)
    text = data.get("text", "")
    voice_id = data.get("voiceId", "")  # pass-through
    if not ELEVENLABS_API_KEY:
        return jsonify({"error": "Server misconfigured: missing ELEVENLABS_API_KEY"}), 500
    if not text:
        return jsonify({"error": "Missing text"}), 400

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    headers = {"xi-api-key": ELEVENLABS_API_KEY, "accept": "audio/mpeg", "content-type": "application/json"}
    resp = requests.post(url, headers=headers, json={"text": text})

    return (resp.content, resp.status_code, {"Content-Type": resp.headers.get("Content-Type", "audio/mpeg")})
```

Notes:
- Keep `.env` out of version control (your global `.gitignore` should already do this).
- The browser never sees `ELEVENLABS_API_KEY`; only your server does.

### 2) Frontend: use `.env.local` for non-secret public config

In Vite, only variables prefixed with `VITE_` are exposed to the client. Do not put secrets here.

1. Create `frontend/.env.local`:
```bash
VITE_API_BASE=http://127.0.0.1:5000
VITE_ELEVENLABS_AGENT_ID=your_agent_id_here
```

2. Use it in the frontend (e.g., `frontend/src/App.jsx`):
```javascript
const API_BASE = import.meta.env.VITE_API_BASE;
const ELEVENLABS_AGENT_ID = import.meta.env.VITE_ELEVENLABS_AGENT_ID;

async function synthesize(text, voiceId) {
  const res = await fetch(`${API_BASE}/tts`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text, voiceId })
  });
  const blob = await res.blob();
  return URL.createObjectURL(blob);
}

// Use agent ID in ConvAI widget
<elevenlabs-convai agent-id={ELEVENLABS_AGENT_ID}></elevenlabs-convai>
```

Windows tip (PowerShell) for temporary session vars (backend only):
```powershell
$env:ELEVENLABS_API_KEY = "sk_your_secret_key_here"
python app/api.py
```

---

## 🧪 Run Locally

### Backend

1) Install Python packages:
```bash
pip install flask flask-cors marshmallow scikit-learn numpy pandas python-dotenv requests
```

2) Start the API:
```bash
python app/api.py
```

- Base URL: `http://127.0.0.1:5000`

Environment variables:
- `ELEVENLABS_API_KEY` (backend only; required if using the `/tts` proxy)
- `ELEVENLABS_AGENT_ID` (backend only; for ConvAI widget configuration)

### Frontend

1) Install dependencies:
```bash
cd frontend
npm install
```

2) Run Dev server:
```bash
npm run dev
```

- App URL: `http://localhost:5173`

---

## 🔌 API Reference

### POST `/recommend`
Returns a list of recommended investors or similar startups.

- Required:
  - `industries`: string[]
  - `stages`: string[]
  - `rs_type`: "content" | "collaborative" | "hybrid" | "startup_similarity"
- Optional:
  - `activityWeight`: number (default 0.5) — used in `hybrid`
  - `investmentWeight`: number (default 0.5) — used in `hybrid`
  - `teamSize`, `foundedYear`, `location`, `businessModel`, `revenueStage`, `customerSegment`: string

Example request:
```json
{
  "industries": ["FinTech", "AI"],
  "stages": ["Seed", "Series A"],
  "rs_type": "hybrid",
  "activityWeight": 0.6,
  "investmentWeight": 0.4,
  "location": "Karachi",
  "businessModel": "B2B",
  "revenueStage": "Pre-Revenue",
  "customerSegment": "SMBs"
}
```

Example response:
```json
{
  "recommendations": [
    {
      "id": 12,
      "Investor Name": "Alpha Ventures",
      "Location": "Dubai",
      "Score": 0.842,
      "Investor Bio": "—",
      "Past Investment Types": "—",
      "Investment Stages": "Seed, Series A"
    }
  ]
}
```

### GET `/investor/{name}`
Details for a specific investor (name is case-insensitive).

Example:
```
/investor/alpha ventures
```

Example response:
```json
{
  "name": "Alpha Ventures",
  "location": "Dubai",
  "industries": ["FinTech", "AI"],
  "ticket_size": "100k-500k",
  "num_investments": 32,
  "recent_year": 2023,
  "raw": { "..." : "..." }
}
```

### GET `/startup/{name}`
Finds a startup in any investor’s portfolio.

Example:
```
/startup/paylink
```

Response:
```json
{
  "Startup Name": "PayLink",
  "Industry": "FinTech",
  "Location": "Karachi",
  "Funding Stage": "Seed",
  "Description": "...",
  "Founded Year": "2021",
  "Team Size": "10-20",
  "Revenue Stage": "Pre-Revenue",
  "Business Model": "B2B",
  "Customer Segment": "SMBs",
  "Investor": "Alpha Ventures",
  "Investor Location": "Dubai"
}
```

### GET `/dropdowns`
Returns options for form dropdowns, sourced from `app/data/labels.json`.

### POST `/tts` (ElevenLabs Proxy)
Text-to-speech synthesis using ElevenLabs API (requires `ELEVENLABS_API_KEY` in environment).

- Required:
  - `text`: string — text to synthesize
  - `voiceId`: string — ElevenLabs voice ID
- Response: Audio file (MP3)

Example request:
```json
{
  "text": "Hello, this is a test of the text-to-speech system.",
  "voiceId": "21m00Tcm4TlvDq8ikWAM"
}
```

Example response: Binary audio data (MP3)

---

## 🧠 Recommendation Modes

- **content**: Encoded similarity across vectors (industry, stage, location, team size, year, business model, revenue stage, customer segment).
- **collaborative**: Aggregates similarity via startups’ historical investor interactions.
- **hybrid**: Weighted blend: `activityWeight * content + investmentWeight * collaborative`.
- **startup_similarity**: Returns startups similar to the input profile.

Scoring uses cosine similarity per feature with normalized weights (only for features present in the request).

---

## 📦 Data Notes

- Ensure `preprocessed_investors.json`, `preprocessed_startups.json`, and `interactions.json` exist under `app/data/`.
- Dropdowns are read from `app/data/labels.json` by the API; the frontend may also use `frontend/public/dropdown_options.json`.

---

## 🛠 Development Tips

- Add/adjust feature weights in `recommender_engine.py` (`calculate_similarity_score`).
- Input validation and preprocessing injection happen in `schemas.py` via `@post_load`.
- CORS is enabled for local dev; adjust origins for production.

---

## 👨‍💻 Author

Built with ❤️ to connect startups and investors efficiently.

