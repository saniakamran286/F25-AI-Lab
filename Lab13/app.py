import joblib
import pandas as pd
from flask import Flask, render_template, request

app = Flask(__name__)
model = joblib.load("model.pkl")
CHOICES = {"Pclass": ["1", "2", "3"], "Sex": ["male", "female"], "Embarked": ["S", "C", "Q"]}
RANGES = {"Age": (0, 100), "SibSp": (0, 10), "Parch": (0, 10), "Fare": (0, 600)}


@app.route("/", methods=["GET", "POST"])
def home():
    result, errors, values = None, [], {}
    if request.method == "POST":
        for name, options in CHOICES.items():
            value = request.form.get(name, "")
            if value not in options:
                errors.append(f"Please select {name}.")
            values[name] = int(value) if value.isdigit() else value
        for name, (low, high) in RANGES.items():
            try:
                number = float(request.form.get(name, ""))
                if not low <= number <= high:
                    errors.append(f"{name} must be between {low} and {high}.")
                values[name] = number
            except ValueError:
                errors.append(f"{name} is missing or not a number.")
        if not errors:
            survived = model.predict(pd.DataFrame([values]))[0]
            result = "Survived" if survived == 1 else "Did not survive"
    return render_template("index.html", result=result, errors=errors,
                           form=request.form, choices=CHOICES, ranges=RANGES)


if __name__ == "__main__":
    app.run()
