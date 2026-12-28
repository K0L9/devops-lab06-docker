# Wersja 1: najprostsza, jeszcze bez optymalizacji
FROM python:3.12
WORKDIR /srv
COPY . .
RUN pip install -r requirements.txt
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--access-logfile", "-", "app:create_app()"]
