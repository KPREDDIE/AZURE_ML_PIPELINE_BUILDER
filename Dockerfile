FROM python:3.13-slim
WORKDIR /app
COPY src/inference/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/inference/*.py ./
COPY approved_model/ /model/
ENV AZUREML_MODEL_DIR=/model
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
USER 10001
EXPOSE 5001
CMD ["uvicorn","app:app","--host","0.0.0.0","--port","5001"]
