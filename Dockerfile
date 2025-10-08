# Use official Python base image
FROM python:3.10-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Set working directory
WORKDIR /app

# Copy project files
COPY . /app

# Install dependencies
RUN pip install --upgrade pip \
 && pip install -r requirements.txt

# Expose Streamlit default port
EXPOSE 8080

# Run Streamlit app
CMD ["streamlit", "run", "asthma_app.py", "--server.port=8080", "--server.address=0.0.0.0"]
