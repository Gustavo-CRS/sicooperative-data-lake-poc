FROM python:3.9-slim-bullseye

# Install Java and other dependencies
RUN apt-get update && \
    apt-get install -y openjdk-11-jre-headless procps && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip3 install --no-cache-dir -r requirements.txt

# Copy application files
COPY . /app

# Run pytest to verify unit tests before executing main
# Then run main script
CMD ["sh", "-c", "pytest tests/ && python main.py"]
