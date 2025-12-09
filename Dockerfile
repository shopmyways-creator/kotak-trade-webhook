FROM python:3.11-slim
WORKDIR /app
COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ . 
ENV PYTHONUNBUFFERED=1
CMD ["gunicorn", "-b", "0.0.0.0:10000", "main:app", "--workers", "2", "--threads", "4"]
