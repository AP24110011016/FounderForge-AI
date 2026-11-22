FROM python:3.11-slim
WORKDIR /app
COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt
COPY . .
# Train the demo models so the API starts with artifacts
RUN python -m ml.src.train_classifier && python -m ml.src.train_success_model && python -m ml.src.train_forecast_model
WORKDIR /app/backend
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
