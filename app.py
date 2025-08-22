from flask import Flask, request, jsonify
import requests
import uuid
import datetime

app = Flask(__name__)

# In-memory storage (restart hone par reset ho jayega)
keys = {}

@app.route('/')
def home():
    return jsonify({
        "message": "API is running!",
        "usage": "/get?num=987654321&key=YOUR_KEY",
        "owner": "@Saksham24_11"
    })

# Generate new key
@app.route('/genkey2411', methods=['GET'])
def generate_key():
    new_key = str(uuid.uuid4())
    keys[new_key] = {
        "activated": False,
        "start_date": None,
        "expiry_date": None,
        "revoked": False
    }
    return jsonify({"new_key": new_key, "validity": "30 days", "status": "Generated but not yet activated"})

# Admin dashboard
@app.route('/admin2411', methods=['GET'])
def admin_dashboard():
    action = request.args.get("action")
    key_to_revoke = request.args.get("key")

    if action == "revoke" and key_to_revoke in keys:
        keys[key_to_revoke]["revoked"] = True
        return jsonify({"message": f"Key {key_to_revoke} revoked successfully!"})

    return jsonify({"all_keys": keys})

# Data fetch endpoint with key validation
@app.route('/get', methods=['GET'])
def get_data():
    num = request.args.get('num')
    user_key = request.args.get('key')

    if not num:
        return jsonify({"error": "Please provide ?num=xxxxxxxxxx&key=YOUR_KEY", "owner": "@Saksham24_11"}), 400
    if not user_key or user_key not in keys:
        return jsonify({"error": "Invalid or missing API key"}), 401

    key_info = keys[user_key]

    # Agar key revoked hai
    if key_info["revoked"]:
        return jsonify({"error": "This key has been revoked"}), 403

    # First time activation
    if not key_info["activated"]:
        start = datetime.datetime.utcnow()
        expiry = start + datetime.timedelta(days=30)
        key_info["activated"] = True
        key_info["start_date"] = start
        key_info["expiry_date"] = expiry

    # Expiry check
    if datetime.datetime.utcnow() > key_info["expiry_date"]:
        return jsonify({"error": "Key expired"}), 403

    try:
        # call external API
        url = f"https://xploide.site/Api.php?num={num}"
        res = requests.get(url, timeout=10)
        data = res.json()

        if isinstance(data, list):
            for item in data:
                item["owner"] = "@Saksham24_11"
        elif isinstance(data, dict):
            data["owner"] = "@Saksham24_11"

        return jsonify(data)

    except Exception as e:
        return jsonify({"error": str(e), "owner": "@Saksham24_11"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)