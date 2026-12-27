
# Import required libraries
from flask import Flask, request, jsonify
import joblib
import pandas as pd

# Initialize Flask application
app = Flask(__name__)

# Load trained Random Forest model
saved_data = joblib.load("house_price_model.pkl")

model = saved_data["model"]
selector = saved_data["selector"]
columns = saved_data["columns"]

print("Random Forest Model Loaded Successfully!")


# Home API Route
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Pakistan House Price Prediction API",
        "status": "API is running successfully"
    })


# House Price Prediction API Route
@app.route("/predict", methods=["POST"])
def predict():

    data = request.get_json()

    # Convert input data into DataFrame
    input_data = pd.DataFrame([data])

    # Encode categorical features
    input_data = pd.get_dummies(input_data)

    # Match training columns
    input_data = input_data.reindex(columns=columns, fill_value=0)

    # Select important features
    input_data = selector.transform(input_data)

    # Predict house price
    prediction = model.predict(input_data)

    return jsonify({
        "predicted_price": round(float(prediction[0]), 2),
        "currency": "PKR"
    })


# Display registered API routes
print("Registered Routes:", app.url_map)


# Run Flask server
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True,
        use_reloader=False
    )
