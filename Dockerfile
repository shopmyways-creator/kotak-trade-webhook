FROM python:3.10

# Set working directory
WORKDIR /app

# Copy requirements first
COPY app/requirements.txt /app/requirements.txt

# Install dependencies
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy all project files
COPY . /app

# Expose Flask port
EXPOSE 10000

# Start Flask server
CMD ["python3", "app/main.py"]

