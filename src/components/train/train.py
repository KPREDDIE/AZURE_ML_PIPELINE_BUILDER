import argparse
import os
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

parser = argparse.ArgumentParser()
parser.add_argument("--training_data", type=str, required=True)
parser.add_argument("--model_output", type=str, required=True)
args = parser.parse_args()

train_path = os.path.join(args.training_data, "train.csv")
df = pd.read_csv(train_path)

X = df.drop("target", axis=1)
y = df["target"]

model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X, y)

os.makedirs(args.model_output, exist_ok=True)
joblib.dump(model, os.path.join(args.model_output, "model.joblib"))
print("Model saved.")
