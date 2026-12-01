import json
import os
import joblib
import numpy as np
import pandas as pd
from opentelemetry import trace
from otel import setup_telemetry

provider = setup_telemetry()
tracer = trace.get_tracer(__name__)
model = None


def init():
    global model
    base_dir = os.getenv("AZUREML_MODEL_DIR", ".")
    model_path = os.path.join(base_dir, "model.joblib")
    if not os.path.exists(model_path):
        for root, _, files in os.walk(base_dir):
            if "model.joblib" in files:
                model_path = os.path.join(root, "model.joblib")
                break
    model = joblib.load(model_path)


def run(raw_data):
    with tracer.start_as_current_span("score_request"):
        payload = json.loads(raw_data)
        inputs = np.array(payload["input_data"])
        if inputs.ndim != 2 or inputs.shape[1] != 4 or not np.isfinite(inputs).all():
            raise ValueError("Expected finite rows of four features")
        predictions = model.predict(pd.DataFrame(inputs, columns=model.feature_names_in_)).tolist()
        return {"predictions": predictions}
