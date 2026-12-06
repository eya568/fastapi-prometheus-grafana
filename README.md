
# FastAPI Monitoring with Prometheus and Grafana

## Description

This project extends a FastAPI application with a monitoring system based on Prometheus and Grafana. Prometheus collects application metrics, including HTTP request counts, response times and error rates. Grafana provides dashboards to visualize application performance and monitor its availability under different traffic conditions.

The project also includes a traffic generation script and a demonstration endpoint to simulate response delays and HTTP errors.

## Technologies

- Python
- FastAPI
- Docker and Docker Compose
- Prometheus
- Grafana
- Pytest

## Project Structure

```text
app/                  FastAPI application
tests/                Automated tests
scripts/              Traffic generation scripts
prometheus/           Prometheus configuration
grafana/              Grafana configuration and dashboards
rapport/              Project report
Dockerfile
docker-compose.yml
requirements.txt
```

## Prerequisites

- Docker Desktop
- Docker Compose

## Configuration

Create a `.env` file in the project root using `.env.example` as a template.

Set your own API key:

```env
API_KEY=your-secret-key
```

Do not commit your `.env` file.

## Démarrage

Start the application and monitoring services:

```powershell
docker compose up -d --build
```

Check the running containers:

```powershell
docker compose ps
```

Stop the services:

```powershell
docker compose down
```

## Accessing the Services

| Service | URL |
|---|---|
| FastAPI | http://localhost:8000 |
| FastAPI documentation | http://localhost:8000/docs |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

Grafana default credentials (if unchanged):

- Username: `admin`
- Password: `admin`

## Traffic Generation

Generate traffic for five minutes:

```powershell
python scripts/generate_traffic.py --duration 300
```

The generated traffic can be used to observe request rates, response times and error rates in Grafana.

## Automated Tests

Run the tests with:

```powershell
pytest -v
```

## Screenshots



- Grafana monitoring dashboard
![img.png](img.png)
- Application behavior under generated traffic
- ![img_2.png](img_2.png)

## Author

Eya Soyed
