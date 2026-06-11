# 🚌 AI Transit Route Recommender

An AI-powered public transport route recommendation system built with FastAPI, OpenRouteService, and Leaflet.js. It fetches up to 3 alternative routes and ranks them using a weighted scoring algorithm based on your travel preference.

---

## Features

- 🗺️ Interactive Leaflet map with dark theme and route polylines
- 🤖 AI scoring engine ranks routes by fastest, least transfers, least walking, or balanced
- 💡 Recommended route highlighted with reason and confidence score
- 📍 Supports any location worldwide (best results with driving/walking modes)
- ⇅ Swap origin and destination with one click
- 📋 Step-by-step directions for each route
- ⚡ Animated loading states and toast notifications
- 🔴 Full error handling with helpful suggestions

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | FastAPI (Python) |
| Routing API | OpenRouteService (free tier) |
| AI Scoring | Custom weighted scoring engine |
| Frontend | HTML / CSS / Vanilla JS |
| Map | Leaflet.js + CartoDB dark tiles |
| Config | python-dotenv + pydantic-settings |

---

## Project Structure
transit-ai/
├── main.py                        # FastAPI app, CORS, static serving
├── requirements.txt
├── .env                           # API keys (not committed)
├── .env.example
├── README.md
├── test_phase2.py                 # Phase 2 endpoint tests
├── test_phase3.py                 # Phase 3 AI scoring tests
├── app/
│   ├── config.py                  # Settings via pydantic-settings
│   ├── models/
│   │   └── route.py               # Pydantic request/response models
│   ├── routers/
│   │   └── routes.py              # POST /routes endpoint
│   └── services/
│       ├── maps_service.py        # ORS API integration + geocoding
│       └── ai_service.py         # Scoring and ranking logic
└── static/
└── index.html                 # Full frontend (map + UI)

---

## Setup & Installation

### 1. Clone the project
```bash
git clone https://github.com/yourusername/transit-ai.git
cd transit-ai
```

### 2. Create a virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Get a free ORS API key
1. Sign up at [https://openrouteservice.org/dev/#/signup](https://openrouteservice.org/dev/#/signup)
2. Confirm your email and log in
3. Copy your API token from the dashboard

### 5. Configure environment
```bash
cp .env.example .env
```
Edit `.env`:
ORS_API_KEY=your_token_here
APP_ENV=development
APP_HOST=0.0.0.0
APP_PORT=8000

### 6. Run the server
```bash
uvicorn main:app --reload
```

### 7. Open the app
http://localhost:8000

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Frontend UI |
| GET | `/health` | Health check |
| POST | `/routes` | Get ranked routes |
| GET | `/routes/test` | Quick browser test |
| GET | `/docs` | Swagger API docs |

### POST /routes — Request body
```json
{
  "origin": "Wuse 2, Abuja, Nigeria",
  "destination": "Maitama, Abuja, Nigeria",
  "mode": "driving",
  "preference": "fastest"
}
```

### Preferences
| Value | Description |
|---|---|
| `fastest` | Minimize travel time (70% weight) |
| `least_transfers` | Minimize connections (70% weight) |
| `least_walking` | Minimize walking distance (70% weight) |
| `balanced` | Equal weight across all factors |

---

## Testing
```bash
# Phase 2 — API endpoint tests
python test_phase2.py

# Phase 3 — AI scoring tests
python test_phase3.py
```

---

## Notes

- ORS free tier does not include public transit data for Nigeria
- Use **driving**, **walking**, or **cycling** modes for best results
- The app works with any city worldwide where ORS has road data
- Nigerian cities like Lagos, Abuja, Port Harcourt, and Owerri work well with driving mode

---

## License
MIT
