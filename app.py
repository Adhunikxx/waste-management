from flask import Flask, render_template, request, jsonify
import json
from flask_cors import CORS
from config import TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE_NUMBER
from twilio.rest import Client

app = Flask(__name__)
CORS(app)

# Load waste data
with open("data/waste_data.json", "r") as file:
    waste_data = json.load(file)

@app.route("/")
def home():
    return render_template("index.html", areas=waste_data.keys(), waste_data=waste_data)

@app.route("/predict", methods=["GET"])
def predict():
    area = request.args.get("area")
    if area in waste_data:
        return jsonify({"prediction": waste_data[area]["status"]})
    return jsonify({"error": "Area not found"}), 404

@app.route("/send_sms", methods=["POST"])
def send_sms():
    data = request.json
    phone_number = data.get("phone")
    message_body = data.get("message")

    if not phone_number or not message_body:
        return jsonify({"error": "Missing phone number or message"}), 400

    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        message = client.messages.create(
            body=message_body,
            from_=TWILIO_PHONE_NUMBER,
            to=phone_number
        )
        return jsonify({"message": "SMS sent successfully!", "sid": message.sid})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)
