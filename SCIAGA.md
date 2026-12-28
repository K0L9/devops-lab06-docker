# Ściąga – Lab6: Docker

Repo: https://github.com/K0L9/devops-lab06-docker · Obraz: https://hub.docker.com/r/k0l9/moja_aplikacja
Sprawozdanie: `Sprawozdania\DEVOPS_Lab6_Koval_Mykola_22887.pdf`

## Co zrobiliśmy (w 30 sekund)
- `hello-world`, potem własna aplikacja Flask w obrazie `moja_aplikacja` (port 8086).
- `docker-compose.yml`: aplikacja + PostgreSQL z wolumenem `lab06_pgdata`.
- Obraz zmniejszony z **1,66 GB do 99 MB** (do pobrania: 429 → 24 MB).
- Publikacja na Docker Hub: `k0l9/moja_aplikacja`, tagi `1.0.0` i `latest`.

## Dlaczego tak
- **Pierwszy Dockerfile celowo prosty**, żeby było co porównać (`porownanie/Dockerfile.1-pelny`).
- **Alpine + dwa etapy**: mały obraz bazowy, w końcowym są tylko biblioteki i kod.
- **`COPY requirements.txt` przed kodem**: zmiana kodu nie instaluje bibliotek od nowa (cache warstw).
- **`USER appuser`**: aplikacja nie działa jako root.
- **Baza bez `ports`**: dostęp ma tylko aplikacja, po nazwie `db`.
- **`service_healthy`**: aplikacja startuje dopiero, gdy baza przyjmuje połączenia.

## Najważniejsze komendy
```powershell
cd C:\Users\koval\devops-labs\lab06-docker
docker build -t moja_aplikacja .
docker run -d --name moja_aplikacja -p 8086:5000 moja_aplikacja
docker images ; docker ps ; docker logs moja_aplikacja
docker rm -f moja_aplikacja
docker images lab06-size                      # cztery warianty rozmiaru
docker-compose up -d ; docker-compose ps      # http://localhost:8086
docker-compose down                           # dane zostają
docker-compose down -v                        # usuwa też dane
docker tag moja_aplikacja k0l9/moja_aplikacja:1.0.0
docker push k0l9/moja_aplikacja:1.0.0
```
Środowisko jest teraz zatrzymane, `docker-compose up -d` uruchamia je od nowa.

## Pytania, które może zadać prowadzący
1. **Czym różni się obraz od kontenera?**
   Obraz to niezmienny szablon z warstw. Kontener to uruchomiony proces na podstawie obrazu, z własną warstwą do zapisu. Z jednego obrazu można uruchomić wiele kontenerów.
2. **Co najbardziej zmniejszyło obraz?**
   Zmiana obrazu bazowego: 1660 → 219 MB (slim), a Alpine dał 99 MB. Same dwa etapy dały tylko 13 MB, bo nic nie było kompilowane.
3. **Jaka jest wada Alpine?**
   Używa musl zamiast glibc. Niektóre pakiety Pythona nie mają dla niego gotowej wersji i trzeba je kompilować.
4. **Skąd aplikacja zna adres bazy?**
   Compose tworzy wspólną sieć z wewnętrznym DNS. Nazwa usługi `db` jest zamieniana na IP kontenera.
5. **Co stanie się z danymi po `docker-compose down`?**
   Zostaną, bo są w wolumenie poza kontenerem. Znikną dopiero po `down -v`.

## Napotkane problemy (krótko)
- `docker images` 99 MB, a Docker Hub 23 MB: miejsce na dysku i skompresowane dane do pobrania to dwie różne wartości.
- `COPY . .` kopiuje też testy → kopiować tylko `app`; `.env` wyklucza `.dockerignore`.
