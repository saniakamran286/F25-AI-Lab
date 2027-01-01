import os
import joblib
import pandas as pd
from flask import Flask, render_template, request

app = Flask(__name__)
model = joblib.load(os.path.join(os.path.dirname(__file__), "model.pkl"))

CHOICES = {
    "gender": ["Female", "Male", "Other"],
    "smoking_history": ["never", "No Info", "former", "current", "not current", "ever"],
    "hypertension": ["0", "1"],
    "heart_disease": ["0", "1"],
}
RANGES = {
    "age": (0, 120),
    "bmi": (10, 100),
    "HbA1c_level": (3, 15),
    "blood_glucose_level": (50, 500),
}
FEATURES = ["gender", "age", "hypertension", "heart_disease", "smoking_history",
            "bmi", "HbA1c_level", "blood_glucose_level"]


def validate(form):
    values, errors = {}, []
    for name, options in CHOICES.items():
        value = form.get(name, "")
        if value not in options:
            errors.append(f"Choose a value for {name}.")
        else:
            values[name] = int(value) if value in ("0", "1") else value
    for name, (low, high) in RANGES.items():
        try:
            number = float(form.get(name, ""))
        except ValueError:
            errors.append(f"{name} must be a number.")
            continue
        if not low <= number <= high:
            errors.append(f"{name} must be between {low} and {high}.")
        values[name] = number
    return values, errors


@app.route("/", methods=["GET", "POST"])
def home():
    result, errors = None, []
    if request.method == "POST":
        values, errors = validate(request.form)
        if not errors:
            row = pd.DataFrame([values], columns=FEATURES)
            label = int(model.predict(row)[0])
            chance = model.predict_proba(row)[0][1] * 100
            text = "Diabetes likely" if label == 1 else "Diabetes unlikely"
            result = f"{text} (estimated probability {chance:.1f}%)"
    return render_template("index.html", result=result, errors=errors,
                           form=request.form, choices=CHOICES, ranges=RANGES,
                           features=FEATURES)


if __name__ == "__main__":
    app.run(debug=False)
