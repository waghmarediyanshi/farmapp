
from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import uuid

app = Flask(__name__)
CORS(app)

contracts = []
users = []

@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "service": "FasalSetu API"})

@app.get("/api/contracts")
def get_contracts():
    return jsonify(contracts)

@app.post("/api/contracts")
def create_contract():
    data = request.get_json(force=True)
    required = ["farmer", "buyer", "crop", "quantity", "price", "location"]
    missing = [x for x in required if data.get(x) in (None, "")]
    if missing:
        return jsonify({"error": "Missing fields", "fields": missing}), 400

    quantity = float(data["quantity"])
    price = float(data["price"])
    contract = {
        "id": "FS-" + uuid.uuid4().hex[:8].upper(),
        "farmer": data["farmer"],
        "buyer": data["buyer"],
        "crop": data["crop"],
        "quantity": quantity,
        "price": price,
        "value": quantity * price,
        "delivery_date": data.get("delivery_date", ""),
        "location": data.get("location", {}),
        "status": "Active",
        "risk_score": 18,
        "buyer_trust": 94,
        "created_at": datetime.utcnow().isoformat() + "Z"
    }
    contracts.append(contract)
    return jsonify(contract), 201



@app.get("/api/farmers")
def all_farmers():
    """Return a farmer dashboard assembled from active contracts."""
    farmers = {}
    for c in contracts:
        farmer = c.get("farmer") or "Unknown Farmer"
        farmers.setdefault(farmer, {
            "farmer": farmer,
            "location": c.get("location") or {},
            "crops": [],
            "contracts": 0
        })
        farmers[farmer]["contracts"] += 1
        crop_item = {
            "crop": c.get("crop"),
            "quantity": c.get("quantity"),
            "price": c.get("price"),
            "status": c.get("status", "Active")
        }
        farmers[farmer]["crops"].append(crop_item)
        if not farmers[farmer]["location"] and c.get("location"):
            farmers[farmer]["location"] = c["location"]

    return jsonify(list(farmers.values()))

@app.get("/api/contracts/nearby")
def nearby_contracts():
    """Return contracts near a latitude/longitude using a simple Haversine calculation."""
    try:
        lat = float(request.args["lat"])
        lon = float(request.args["lon"])
        radius_km = float(request.args.get("radius_km", 100))
    except (KeyError, ValueError):
        return jsonify({"error": "lat and lon are required"}), 400

    from math import radians, sin, cos, asin, sqrt

    def distance_km(lat1, lon1, lat2, lon2):
        r = 6371.0
        dlat = radians(lat2 - lat1)
        dlon = radians(lon2 - lon1)
        a = sin(dlat/2)**2 + cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
        return 2*r*asin(sqrt(a))

    results = []
    for c in contracts:
        loc = c.get("location") or {}
        if "lat" not in loc or "lon" not in loc:
            continue
        try:
            d = distance_km(lat, lon, float(loc["lat"]), float(loc["lon"]))
        except (TypeError, ValueError):
            continue
        if d <= radius_km:
            item = dict(c)
            item["distance_km"] = round(d, 2)
            results.append(item)

    results.sort(key=lambda x: x["distance_km"])
    return jsonify(results)


@app.get("/api/farmers/nearby")
def nearby_farmers():
    """Return farmer contracts near a buyer's coordinates."""
    try:
        lat = float(request.args["lat"])
        lon = float(request.args["lon"])
        radius_km = float(request.args.get("radius_km", 50))
    except (KeyError, ValueError):
        return jsonify({"error": "lat and lon are required"}), 400

    from math import radians, sin, cos, asin, sqrt

    def distance_km(lat1, lon1, lat2, lon2):
        r = 6371.0
        dlat = radians(lat2 - lat1)
        dlon = radians(lon2 - lon1)
        a = sin(dlat/2)**2 + cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
        return 2*r*asin(sqrt(a))

    seen = {}
    for c in contracts:
        loc = c.get("location") or {}
        if loc.get("lat") is None or loc.get("lon") is None:
            continue
        try:
            d = distance_km(lat, lon, float(loc["lat"]), float(loc["lon"]))
        except (TypeError, ValueError):
            continue
        if d <= radius_km:
            key = (c["farmer"], c["crop"])
            item = dict(c)
            item["distance_km"] = round(d, 2)
            seen[key] = item

    results = sorted(seen.values(), key=lambda x: x["distance_km"])
    return jsonify(results)

@app.post("/api/chat")
def chat():
    """Lightweight demo assistant. Replace with an LLM provider in production."""
    data = request.get_json(force=True)
    message = (data.get("message") or "").strip().lower()
    context = data.get("context") or {}

    if not message:
        return jsonify({"reply": "Please type a question. I can help with contracts, farmers nearby, price, risk and payments."})

    if any(k in message for k in ["near", "nearby", "closest", "farmer"]):
        reply = "I can help you find nearby farmers. Open Location, allow GPS access, and choose a search radius. I can then show farmers, crops and distance."
    elif any(k in message for k in ["risk", "weather", "failure"]):
        reply = "For contract risk, I check signals such as weather risk, crop-production risk, price risk and buyer risk. A high score means you should review quantity or delivery terms."
    elif any(k in message for k in ["price", "rate", "cost"]):
        reply = "For price discussions, compare the agreed contract price with the current market reference and consider a minimum price floor plus limited upside protection."
    elif any(k in message for k in ["contract", "agreement"]):
        reply = "A good contract should include farmer, buyer, crop, quantity, price, quality standard, delivery date, payment terms and cancellation/dispute rules."
    elif any(k in message for k in ["payment", "money", "paid"]):
        reply = "Keep payment status linked to the contract and delivery evidence. In a production system, use a regulated payment provider or escrow arrangement."
    elif any(k in message for k in ["dispute", "quality", "damage"]):
        reply = "For a dispute, keep the signed contract, crop/quality evidence, delivery records and payment records together. This creates an evidence trail for resolution."
    elif any(k in message for k in ["hello", "hi", "namaste"]):
        reply = "Namaste! I am FasalSetu Assistant. I can help you find nearby farmers, understand contract risk, compare prices, and prepare a crop contract."
    else:
        reply = "I can help with four things: 📍 nearby farmers, 🧠 contract risk, 💰 price protection, and 📄 contract terms. What would you like to know?"

    return jsonify({"reply": reply, "assistant": "FasalSetu AI Assistant", "context": context})


@app.post("/api/quality/analyze")
def analyze_quality():
    """Demo visual quality analysis endpoint.
    It returns illustrative results; a production version would call a trained
    computer-vision model and use real mandi/market data for pricing.
    """
    data = request.get_json(force=True)
    crop = (data.get("crop") or "Tomato").strip()
    photos = int(data.get("photos", 0))
    if photos < 2:
        return jsonify({"error": "Please provide at least 2 photos."}), 400

    profiles = {
        "Tomato": {"score": 82, "grade": "A", "freshness": 90, "damage": 8, "colour": 85, "disease": "Low", "price": "₹28–32/kg"},
        "Potato": {"score": 79, "grade": "A", "freshness": 87, "damage": 10, "colour": 82, "disease": "Low", "price": "₹22–28/kg"},
        "Wheat": {"score": 88, "grade": "A", "freshness": 92, "damage": 5, "colour": 90, "disease": "Low", "price": "₹24–30/kg"},
        "Onion": {"score": 76, "grade": "B", "freshness": 82, "damage": 13, "colour": 78, "disease": "Low–Medium", "price": "₹18–24/kg"}
    }
    result = profiles.get(crop, {"score": 80, "grade": "A", "freshness": 86, "damage": 10, "colour": 82, "disease": "Low", "price": "Market-linked"})
    result = dict(result)
    result["crop"] = crop
    result["photos"] = photos
    result["recommendation"] = "Recommended for premium market." if result["grade"] == "A" else "Suitable for standard market; review pricing before sale."
    result["limitations"] = [
        "Phone images can only assess visible characteristics.",
        "Moisture %, pesticide residue, protein %, internal damage and similar properties need suitable physical/lab tests."
    ]
    return jsonify(result)

@app.post("/api/risk")
def risk():
    data = request.get_json(force=True)
    weather = float(data.get("weather_risk", 0))
    crop = float(data.get("crop_risk", 0))
    price = float(data.get("price_risk", 0))
    buyer = float(data.get("buyer_risk", 0))
    score = round(min(100, weather*.35 + crop*.30 + price*.20 + buyer*.15))
    level = "Low" if score < 35 else "Medium" if score < 65 else "High"
    recommendation = (
        "Contract looks stable. Continue normal monitoring."
        if score < 35 else
        "Consider renegotiating quantity or delivery terms."
        if score < 65 else
        "High risk: renegotiate quantity, delivery, or source through an FPO."
    )
    return jsonify({"score": score, "level": level, "recommendation": recommendation})

@app.post("/api/users")
def create_user():
    data = request.get_json(force=True)
    user = {
        "id": "U-" + uuid.uuid4().hex[:7].upper(),
        "name": data.get("name", ""),
        "role": data.get("role", "farmer"),
        "phone": data.get("phone", "")
    }
    users.append(user)
    return jsonify(user), 201

@app.get("/api/stats")
def stats():
    total = sum(c["value"] for c in contracts)
    return jsonify({
        "contracts": len(contracts),
        "contracted_value": total,
        "avg_risk": round(sum(c["risk_score"] for c in contracts)/len(contracts)) if contracts else 18,
        "avg_trust": round(sum(c["buyer_trust"] for c in contracts)/len(contracts)) if contracts else 94
    })


# Demo data for the hackathon dashboard.
contracts.extend([
    {"id":"FS-DEMO01","farmer":"Ravi Patil","buyer":"ABC Foods","crop":"Soybean","quantity":5000,"price":42,"value":210000,"delivery_date":"","location":{"name":"Wardha, Maharashtra","lat":20.7453,"lon":78.6022},"status":"Active","risk_score":18,"buyer_trust":94,"created_at":""},
    {"id":"FS-DEMO02","farmer":"Ravi Patil","buyer":"Green Basket","crop":"Wheat","quantity":2500,"price":31,"value":77500,"delivery_date":"","location":{"name":"Wardha, Maharashtra","lat":20.7453,"lon":78.6022},"status":"Active","risk_score":22,"buyer_trust":91,"created_at":""},
    {"id":"FS-DEMO03","farmer":"Meena Deshmukh","buyer":"FreshMart","crop":"Tomato","quantity":1800,"price":28,"value":50400,"delivery_date":"","location":{"name":"Amravati, Maharashtra","lat":20.9374,"lon":77.7796},"status":"Active","risk_score":25,"buyer_trust":93,"created_at":""},
    {"id":"FS-DEMO04","farmer":"Suresh Jadhav","buyer":"AgroLink","crop":"Cotton","quantity":4200,"price":68,"value":285600,"delivery_date":"","location":{"name":"Akola, Maharashtra","lat":20.7002,"lon":77.0082},"status":"Active","risk_score":31,"buyer_trust":89,"created_at":""},
    {"id":"FS-DEMO05","farmer":"Asha Wankhede","buyer":"Bharat Foods","crop":"Rice","quantity":3500,"price":39,"value":136500,"delivery_date":"","location":{"name":"Nagpur, Maharashtra","lat":21.1458,"lon":79.0882},"status":"Active","risk_score":16,"buyer_trust":96,"created_at":""},
    {"id":"FS-DEMO06","farmer":"Vijay More","buyer":"CityFresh","crop":"Maize","quantity":6000,"price":24,"value":144000,"delivery_date":"","location":{"name":"Bhandara, Maharashtra","lat":21.1700,"lon":79.6500},"status":"Active","risk_score":20,"buyer_trust":92,"created_at":""}
])

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
