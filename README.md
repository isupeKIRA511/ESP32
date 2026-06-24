# IRAQI WALL-E Backend

FastAPI backend for the IRAQI WALL-E agricultural robot. It receives ESP32-S telemetry, ESP32-CAM images, backend YOLO detections, alerts, robot commands, GPS paths, disease reports, and dashboard statistics.

The backend is designed for local network mode. ESP32-S, ESP32-CAM, the backend, and the React dashboard can run on the same Wi-Fi network or laptop hotspot without internet. The external disease API is optional and fails gracefully when disabled or unreachable.

## Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` as needed. CORS origins are a comma-separated string:

```env
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
DEVICE_API_TOKEN=change-this-token
ENABLE_EXTERNAL_DISEASE_API=false
```

## Run Without Internet

After dependencies are installed, internet is not required for normal local testing:

```bash
alembic upgrade head
uvicorn app.main:app --host 0.0.0.0 --port 5000
```

Open Swagger at:

```text
http://localhost:5000/docs
```

SQLite tables can be created with Alembic using `alembic upgrade head`. For classroom demos, the app also creates missing tables on startup so a fresh SQLite database works even if you skip the migration command.

## YOLO Model

Place your trained model here:

```text
models/best.pt
```

If the file is missing, the backend still starts. `/api/model/status` will show `loaded: false`, image uploads will still be saved, and detections will be an empty list until the model is added or reloaded.

## Local Network ESP32 Setup

ESP32 devices must use the laptop IP address, not `localhost`. `localhost` on ESP32 means the ESP32 itself.

Find the laptop IP:

macOS:

```bash
ipconfig getifaddr en0
```

Windows:

```powershell
ipconfig
```

Linux:

```bash
hostname -I
```

If the laptop IP is `192.168.1.25`, ESP32 should send requests to:

```text
http://192.168.1.25:5000
```

## Demo Data Before Hardware

Seed sample robots, telemetry, detections, images, alerts, commands, disease reports, GPS path points, and weekly stats:

```bash
python seed_demo_data.py
```

Then test in Swagger or with:

```bash
curl http://localhost:5000/api/robot/status?robotId=iraqi-wall-e
curl "http://localhost:5000/api/telemetry/path?robotId=iraqi-wall-e"
curl http://localhost:5000/api/stats/weekly?robotId=iraqi-wall-e
```

## Endpoint Tests

Health:

```bash
curl http://localhost:5000/api/health
```

Device connection:

```bash
curl http://localhost:5000/api/device/ping
```

Telemetry from ESP32-S:

```bash
curl -X POST http://localhost:5000/api/telemetry \
  -H "Content-Type: application/json" \
  -H "X-Device-Token: change-this-token" \
  -d '{"robotId":"iraqi-wall-e","lat":33.315245,"lng":44.366118,"speed":0.8,"soilTemperature":27.5,"soilMoisture":63,"soilHumidity":45,"soilPH":6.8,"obstacleDistance":75,"battery":78,"batteryVoltage":7.6,"mode":"auto","gpsStatus":"active","esp32Status":"connected"}'
```

ESP32-S command polling:

```bash
curl "http://localhost:5000/api/robot/command/latest?robotId=iraqi-wall-e"
```

ESP32-S command ack:

```bash
curl -X POST http://localhost:5000/api/robot/command/ack \
  -H "Content-Type: application/json" \
  -H "X-Device-Token: change-this-token" \
  -d '{"robotId":"iraqi-wall-e","commandId":1,"status":"executed"}'
```

ESP32-CAM image upload:

```bash
curl -X POST http://localhost:5000/api/images \
  -H "X-Device-Token: change-this-token" \
  -F "robotId=iraqi-wall-e" \
  -F "lat=33.315245" \
  -F "lng=44.366118" \
  -F "image=@plant.jpg"
```

AI inference always runs on the backend. ESP32-CAM only captures and uploads the image.

## Dashboard Endpoints

Useful React dashboard endpoints:

```text
GET  /api/robot/status?robotId=iraqi-wall-e
GET  /api/telemetry/latest?robotId=iraqi-wall-e
GET  /api/telemetry/history?robotId=iraqi-wall-e&limit=100
GET  /api/telemetry/path?robotId=iraqi-wall-e&fromDate=2026-06-10&toDate=2026-06-17
GET  /api/images/latest?robotId=iraqi-wall-e
GET  /api/detections?category=Disease
GET  /api/detections/map?robotId=iraqi-wall-e
GET  /api/alerts?resolved=false
POST /api/robot/control
POST /api/images/capture
GET  /api/model/status
GET  /api/stats/summary?robotId=iraqi-wall-e
GET  /api/stats/weekly?robotId=iraqi-wall-e
```

Uploaded files are served from:

```text
/uploads/images/
/uploads/predictions/
/uploads/crops/
```

## Troubleshooting

If ESP32 cannot connect, confirm the laptop and ESP32 are on the same Wi-Fi or hotspot, use the laptop IP instead of `localhost`, and start Uvicorn with `--host 0.0.0.0`.

If uploads return `invalid_device_token`, send `X-Device-Token` matching `.env`.

If the external disease API is offline, detections and alerts are still saved. Disease reports record the API error or disabled status.

If YOLO is not loaded, check `models/best.pt` and `/api/model/status`; the backend remains usable without the model.
# ESP32
