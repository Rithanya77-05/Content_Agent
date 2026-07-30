FROM python:3.12-slim

# Security: run as non-root
RUN addgroup --system app && adduser --system --ingroup app app

WORKDIR /app

# Install dependencies first (layer cache)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source
COPY app/ ./app/

# Switch to non-root user
USER app

EXPOSE 8000

# HOST must be 0.0.0.0 so Docker can route traffic into the container
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
