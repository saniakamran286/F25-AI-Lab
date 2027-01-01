import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

data = pd.read_csv("diabetes_prediction_dataset.csv").drop_duplicates()
X = data.drop(columns="diabetes")
y = data["diabetes"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

text_cols = ["gender", "smoking_history"]
number_cols = [c for c in X.columns if c not in text_cols]
prepare = ColumnTransformer([
    ("text", OneHotEncoder(handle_unknown="ignore"), text_cols),
    ("numbers", StandardScaler(), number_cols)])
model = Pipeline([("prepare", prepare),
                  ("classifier", LogisticRegression(max_iter=1000))])
model.fit(X_train, y_train)

pred = model.predict(X_test)
print("Accuracy:", accuracy_score(y_test, pred))
print(classification_report(y_test, pred))
joblib.dump(model, "model.pkl")
