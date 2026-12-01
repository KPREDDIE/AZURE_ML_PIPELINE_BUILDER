import json
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import score
@asynccontextmanager
async def lifespan(app):
    score.init()
    yield
    if score.provider:
        score.provider.force_flush()
app = FastAPI(lifespan=lifespan)
class Payload(BaseModel):
    input_data: list[list[float]]
@app.get('/healthz')
def health(): return {'status':'ok'}
@app.get('/readyz')
def ready():
    if score.model is None: raise HTTPException(503)
    return {'status':'ready'}
@app.post('/predict')
def predict(payload: Payload):
    try: return score.run(json.dumps(payload.model_dump()))
    except ValueError as exc: raise HTTPException(422, str(exc)) from exc
