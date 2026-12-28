# Lab06 – Konteneryzacja aplikacji w środowisku Docker

Prosta aplikacja Flask (strona główna, `/health`, notatki) i PostgreSQL uruchamiane przez Docker Compose.
Gotowy obraz: [k0l9/moja_aplikacja](https://hub.docker.com/r/k0l9/moja_aplikacja) na Docker Hub.

## Uruchomienie

Sama aplikacja, bez bazy:

```powershell
docker build -t moja_aplikacja .
docker run -d --name moja_aplikacja -p 8086:5000 moja_aplikacja
curl.exe http://localhost:8086/health
docker rm -f moja_aplikacja
```

Aplikacja z bazą danych:

```powershell
Copy-Item .env.example .env      # i wpisz własne hasło
docker-compose up -d
docker-compose ps
docker-compose down              # dane zostają w wolumenie
docker-compose down -v           # usuwa także dane
```

Obraz z Docker Hub, bez budowania:

```powershell
docker run --rm -p 8086:5000 k0l9/moja_aplikacja:1.0.0
```

## Endpointy

| Adres | Działanie |
|---|---|
| `GET /` | strona z nazwą kontenera, stanem bazy i notatkami |
| `GET /health` | stan aplikacji i bazy; 503, gdy baza nie odpowiada |
| `GET /api/notes`, `POST /api/notes` | odczyt i zapis notatek (`{"text": "..."}`) |

## Rozmiar obrazu

| Wariant | Na dysku | Do pobrania |
|---|---|---|
| 1. `python:3.12`, jeden etap | 1660 MB | 429 MB |
| 2. `python:3.12-slim`, bez cache pip | 219 MB | 54 MB |
| 3. jak 2, budowanie dwuetapowe | 206 MB | 51 MB |
| 4. `python:3.12-alpine`, dwuetapowe (`Dockerfile`) | 99 MB | 24 MB |

Warianty 1–3 są w folderze `porownanie/`. Budowanie: `docker build -f porownanie/Dockerfile.2-slim -t test .`

## Testy

```powershell
pip install -r requirements-dev.txt
python -m pytest
```
