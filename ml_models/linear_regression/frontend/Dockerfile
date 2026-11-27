FROM python: 3.10-slim

WORKDIR /backend

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

#ENTRENA Y GENERA EL ARTEFACTO EN BUILD
RUN python train.py

EXPOSE 8000
CMD gunicorn config.wsgi:application --bind 0.0.0.0:$PORT:-8001