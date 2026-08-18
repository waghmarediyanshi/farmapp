
# FasalSetu Full-Stack SIH Prototype

## Stack
- Frontend: HTML, CSS, JavaScript
- Backend: Python + Flask
- API: REST + JSON
- CORS enabled for local frontend development

## Run backend

Windows:
```bash
cd backend
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Mac/Linux:
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Backend runs at:
http://localhost:5000

## Run frontend

The easiest demo option:
- Open `frontend/index.html` directly in Chrome.

If the browser blocks local API requests, run a tiny static server:

```bash
cd frontend
python -m http.server 5500
```

Then open:
http://localhost:5500

## API endpoints

GET `/api/health`
GET `/api/contracts`
GET `/api/farmers`
GET `/api/farmers/nearby?lat=...&lon=...&radius_km=50`
POST `/api/contracts`
POST `/api/risk`
POST `/api/quality/analyze`
POST `/api/chat`
POST `/api/users`
GET `/api/stats`

## Important
The current backend stores data in memory for a hackathon demo. Restarting Flask clears contracts/users.

For production, replace the in-memory lists with PostgreSQL and add authentication, authorization, payment integration, secure secrets, audit logging, and proper legal review.

## New features
- Buyer location search for nearby farmers/contracts using browser GPS and Haversine distance.
- Floating FasalSetu AI Assistant connected to `/api/chat`.
- The demo assistant is rule-based so it works without an external AI key. For production, connect `/api/chat` to a hosted LLM provider and add authentication/rate limits.

## Farmer marketplace dashboard
The frontend includes a searchable/filterable dashboard of multiple farmers. Each farmer card lists the crops they grow, available quantity, price and location. Demo farmers are preloaded in the Flask backend so the SIH presentation has data immediately.

## AI Quality Check
The UI lets a farmer choose produce and upload 2–3 camera images. The backend returns a demo visual-quality score, grade, freshness, visible damage, colour uniformity, disease/rot risk and an indicative price range. The demo explicitly does not claim to measure moisture, pesticide residue, protein, or internal damage from a phone camera. Production should use a validated computer-vision model plus local mandi/market data for pricing.
