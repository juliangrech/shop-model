# Shop Model

A machine learning model that predicts whether a shop item
will sell based on its price.

## Requirements

- Python 3.12
- Python virtual environment (venv)

## Installation

Run these commands from the project folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -m pip install -e ".[dev]"
cp env.example .env
```

## Run the tests

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest
```

## Train the model

```bash
shop-train
```

The trained model is saved to:

models/model.joblib

## Configuration

Shared settings are stored in config/config.yaml.

Machine-specific settings are stored in .env.

Do not share .env if it contains secrets.

## Run the Prediction API

First, train the model:

```bash
shop-train
```

Start the API server:

```bash
uvicorn shop_model.api:app --port 8888
```

Open a second terminal and check the health endpoint:

```bash
curl http://localhost:8888/health
```

Send a prediction request:

```bash
curl -X POST http://localhost:8888/predict \
  -H "Content-Type: application/json" \
  -d '{"price": 20}'
```

To test the API in a browser, visit:

http://localhost:8888/docs

Press Ctrl+C in the server terminal to stop the API.

## Running the Application with Docker

The application can be packaged and run inside a Docker
container. This ensures that the Python version, dependencies,
application code and trained model are packaged together.

### 1. Build the Docker Image

From the main project folder, run:

```bash
docker build -t shop-model:0.1 .
```

This creates a Docker image containing the application,
its dependencies and the trained machine learning model.

### 2. Run the Docker Container

```bash
docker run -d --name shop-api -p 8888:8888 shop-model:0.1
```

The API runs in the background on port 8888.

Check that the container is running:

```bash
docker ps
```

### 3. Test the API

Check the health endpoint:

```bash
curl http://localhost:8888/health
```

Expected response:

```json
{"status":"ok"}
```

Request a prediction for a product costing 20 euros:

```bash
curl -X POST http://localhost:8888/predict \
  -H "Content-Type: application/json" \
  -d '{"price":20}'
```

Expected response:

```json
{"price":20.0,"probability_sold":0.675}
```

The prediction gives the estimated probability that
the product will sell.

Interactive API documentation is available at:

http://localhost:8888/docs

### 4. View Container Logs

```bash
docker logs shop-api
```

To follow logs in real time:

```bash
docker logs -f shop-api
```

Press Ctrl+C to stop following logs.

### 5. Configure the Container

Environment variables can be passed when starting a container.

For example, to show warnings and errors instead of
ordinary INFO messages:

```bash
docker run -d --name shop-api -p 8888:8888 \
  -e LOG_LEVEL=WARNING shop-model:0.1
```

Alternatively, use the local environment file:

```bash
docker run -d --name shop-api -p 8888:8888 \
  --env-file .env shop-model:0.1
```

Only run one container named shop-api at a time.
Stop and remove the existing container before replacing it.

### 6. Use an External Trained Model

Train the model locally:

```bash
shop-train
```

Run the container with the local models folder mounted:

```bash
docker run -d --name shop-api -p 8888:8888 \
  -v "$(pwd)/models:/app/models" shop-model:0.1
```

This allows the container to access the trained model
stored outside Docker.

### 7. Stop and Remove the Container

Stop the container:

```bash
docker stop shop-api
```

Remove the stopped container:

```bash
docker rm shop-api
```

Removing the container does not remove the Docker image
or the locally stored project files.

### 8. Docker Image Versions

Build a new version of the Docker image:

```bash
docker build -t shop-model:0.2 .
```

List available images:

```bash
docker images
```

Image tags help identify different application versions.

### Notes

- The Docker image is based on Python 3.12.
- The model is trained during the image build.
- The API listens on port 8888.
- The .dockerignore file excludes local virtual environments,
  environment secrets and previously trained model files.
- The Docker image can run without activating the local
  Python virtual environment.

## Session 4 - Docker Compose and PostgreSQL

The application now uses Docker Compose to run two
connected services:

- API: Makes predictions using the trained model.
- PostgreSQL: Stores predictions in a database.

### Start the Services

Build and start both containers:

```bash
docker compose up -d --build
```

Check their status:

```bash
docker compose ps
```

The API should be running and PostgreSQL should
be marked as healthy.

### Test the Prediction API

Send a prediction request:

```bash
curl -X POST http://localhost:8888/predict \
  -H "Content-Type: application/json" \
  -d '{"price":20}'
```

The API returns the predicted probability of sale.

### View Stored Predictions

Run:

```bash
docker compose exec db psql -U shop -d shop -c "SELECT * FROM predictions;"
```

Count the stored predictions:

```bash
docker compose exec db psql -U shop -d shop -c "SELECT count(*) FROM predictions;"
```

Each prediction includes its price, probability,
timestamp and model version.

### View Logs

```bash
docker compose logs
```

To follow API logs:

```bash
docker compose logs -f api
```

### Stop the Services

```bash
docker compose down
```

This removes the containers and network but keeps
the PostgreSQL database volume.

Restart the services using:

```bash
docker compose up -d
```

The stored predictions remain available.

### Important: Database Persistence

PostgreSQL uses a named Docker volume called db-data.

The command:

```bash
docker compose down -v
```

also deletes the database volume and its stored data.

Use this command only when intentionally resetting
the database.

### Configuration

The database password is stored in the local .env
file using DB_PASSWORD.

The env.example file contains a placeholder password.

Never commit or share actual database passwords.


## Session 4 - Prometheus and Grafana Monitoring

The application uses Prometheus and Grafana to monitor
prediction requests, latency and input values.

### Start the Monitoring Services

```bash
docker compose up -d --build
```

Check that all four services are running:

```bash
docker compose ps
```

### Open the Monitoring Dashboard

- Grafana: http://localhost:3000
- Prometheus: http://localhost:9090
- API metrics: http://localhost:8888/metrics

Grafana displays request rate, latency, average input
values and the distribution of prediction inputs.

### Generate Traffic

Run from the project directory with the virtual
environment activated:

```bash
python3 monitoring/traffic.py --field price --mean 23 --sd 12 --duration 300
```

This generates approximately five prediction requests
per second for five minutes.

### Simulate an API Outage

While generating traffic, stop the API:

```bash
docker compose stop api
```

Prometheus reports the API target as DOWN, and
Grafana shows an interruption in request activity.

Restart the API:

```bash
docker compose start api
```

Prometheus should report the target as UP again.

### Monitoring Metrics

- predictions_total: Total predictions served.
- prediction_latency_seconds: Prediction processing time.
- prediction_input: Distribution of submitted prices.

Metrics help identify service outages, performance
problems and changes in the model's input data.

## Data Drift Experiment

Data drift was simulated by changing the average
product price submitted to the prediction API.

Normal traffic:

```bash
python3 monitoring/traffic.py --field price --mean 23 --sd 12 --duration 300
```

Drifted traffic:

```bash
python3 monitoring/traffic.py --field price --mean 35 --sd 12 --duration 300
```

### Observations

- The average input price increased from around
  23 euros to 35 euros.
- The input price distribution shifted towards
  higher values.
- The API continued processing prediction requests.
- Prediction latency remained relatively stable.

### Conclusion

Data drift occurs when the distribution of input
data changes compared with the training data.

Monitoring input distributions helps detect changes
that may affect model reliability, even when the
API is functioning normally.
