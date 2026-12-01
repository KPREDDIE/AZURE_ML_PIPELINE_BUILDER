import argparse
import shutil
import json
import os
import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report

parser = argparse.ArgumentParser()
parser.add_argument("--model_input", type=str, required=True)
parser.add_argument("--test_data", type=str, required=True)
parser.add_argument("--evaluation_output", type=str, required=True)
parser.add_argument("--approved_model", required=True)
parser.add_argument("--min_accuracy", type=float, default=0.85)
args = parser.parse_args()

model = joblib.load(os.path.join(args.model_input, "model.joblib"))
test_df = pd.read_csv(os.path.join(args.test_data, "test.csv"))
X_test = test_df.drop("target", axis=1)
y_test = test_df["target"]

preds = model.predict(X_test)
accuracy = accuracy_score(y_test, preds)
report = classification_report(y_test, preds, output_dict=True)

os.makedirs(args.evaluation_output, exist_ok=True)
with open(os.path.join(args.evaluation_output, "metrics.json"), "w", encoding="utf-8") as f:
    json.dump({"accuracy": accuracy, "report": report}, f, indent=2)

print(f"Accuracy: {accuracy:.4f}")

if not 0 <= args.min_accuracy <= 1 or accuracy < args.min_accuracy:
    raise SystemExit("Evaluation gate rejected model")
os.makedirs(args.approved_model, exist_ok=True)
shutil.copyfile(os.path.join(args.model_input, "model.joblib"), os.path.join(args.approved_model, "model.joblib"))
