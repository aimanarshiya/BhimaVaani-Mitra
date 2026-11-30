FROM python:3.11-slim-bookworm

# Install system dependencies for WeasyPrint (PDF generation) and fonts.
# Using python:3.11-slim-bookworm (Debian Bookworm) for stable package names.
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpango-1.0-0 \
    libpangoft2-1.0-0 \
    libgdk-pixbuf2.0-0 \
    libffi-dev \
    libcairo2 \
    fonts-noto \
    fonts-noto-cjk \
    curl \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies first (layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create directories for uploads and PDFs
RUN mkdir -p /app/uploads /app/pdfs /app/tts_cache

# Non-root user for security
RUN adduser --disabled-password --gecos "" bhima && \
    chown -R bhima:bhima /app
USER bhima

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
