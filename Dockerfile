# Use the official Python 3.13 slim image
FROM python:3.13-slim

# Set the working directory
WORKDIR /app

# Install system dependencies required for FAISS and compiling some Python packages
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements file and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code into the container
COPY . .

# Expose the port that Streamlit uses
EXPOSE 8501

# Set Streamlit-specific environment variables for Docker
ENV STREAMLIT_SERVER_PORT=8501
ENV STREAMLIT_SERVER_ADDRESS=0.0.0.0

# Start the Streamlit application
CMD ["streamlit", "run", "app.py"]
