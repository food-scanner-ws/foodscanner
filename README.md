# FoodScanner

FoodScanner is a smart calorie tracking application that uses AI to analyze food images, estimate calories, and provide nutritional insights.

## Architecture

```
User -> Nginx (Reverse Proxy) -> Frontend (Next.js)
                                     |
                                     v
                             Backend (FastAPI) <-> Database (SQLite/PostgreSQL)
                                     |
                                     v
                        Inference Service (PyTorch)
```

## Features
- **Image Upload:** Upload food images to get AI-powered calorie estimates.
- **Nutrition Tracking:** Keep track of daily meals and caloric intake.
- **Weekly Reports:** Automated email summaries of dietary habits.
- **Privacy First:** Configurable image retention policies.
- **Scalable AI:** Separated inference service for scalable GPU utilization.

## Tech Stack
- **Frontend:** Next.js, React, Tailwind CSS
- **Backend:** Python, FastAPI, SQLAlchemy
- **Inference:** Python, PyTorch, Transformers (Hugging Face)
- **Database:** SQLite (Dev), PostgreSQL (Production ready)
- **Infrastructure:** Docker, Docker Compose, Nginx

## Prerequisites
- Docker and Docker Compose (v2)
- Git
- Make (optional, for automation)
- NVIDIA Drivers & nvidia-container-toolkit (optional, for GPU inference)

## Quick Start (Docker Compose)

1. Clone the repository:
   ```bash
   git clone <repo-url> foodscanner
   cd foodscanner
   ```
2. Run the setup script:
   ```bash
   bash scripts/setup.sh
   ```
3. Access the application:
   - Frontend: `http://localhost:3000`
   - Backend API Docs: `http://localhost:8000/docs`
   - Inference API Docs: `http://localhost:8001/docs`

## Development Setup (Without Docker)

If you prefer to run services natively:

### Database
Ensure SQLite is available or start a local PostgreSQL server.

### Backend & Inference
1. Create virtual environments for both `backend` and `inference` directories:
   ```bash
   python -m venv backend/venv
   source backend/venv/bin/activate
   pip install -r backend/requirements.txt
   ```
2. Set `.env` file from `.env.example`.
3. Start the services:
   ```bash
   cd backend && uvicorn app.main:app --reload --port 8000
   cd inference && uvicorn app.main:app --reload --port 8001
   ```

### Frontend
1. Install dependencies:
   ```bash
   cd frontend
   npm install
   ```
2. Start development server:
   ```bash
   npm run dev
   ```

## Environment Variables Reference
- `SECRET_KEY`: Cryptographic secret for JWT/sessions.
- `MODEL_TYPE`: `mock` (returns static data for dev) or `blip` (actual model).
- `MODEL_DEVICE`: `cpu`, `cuda`, or `auto`.
- `IMAGE_RETENTION`: `delete` (discard image after inference) or `keep` (save to disk).
- `REPORT_EMAIL`: Target email for weekly summaries.
- SMTP variables configured for sending reports.

## API Documentation Summary
- **Backend (`/api/v1`)**
  - `POST /scan`: Upload image, proxy to inference, save result.
  - `GET /meals`: List user's logged meals.
  - `GET /reports`: Trigger or retrieve reports.
- **Inference (`/`)**
  - `POST /predict`: Receives image, returns identified food items and calorie estimates.

## AI Model Configuration
### Mock Model
Set `MODEL_TYPE=mock` in your `.env`. This returns instantaneous, randomized or static JSON without loading heavy weights. Best for UI development.

### BLIP Model
Set `MODEL_TYPE=blip`. The application will download and cache the BLIP model on first run in the `model_cache` volume. Be sure to configure `MODEL_DEVICE=cuda` if you uncommented the GPU reservations in `docker-compose.yml`.

### Custom Models
Add a new model class in `inference/app/models/` implementing the common prediction interface, then register it in the model factory.

## Privacy & Security Notes
- Images are processed locally in your container. No external API calls are made for inference.
- Use `IMAGE_RETENTION=delete` to ensure uploaded food photos are wiped immediately after analysis.

## Weekly Email Report Setup
Ensure `SMTP_*` variables are correct. A scheduled task (like Celery or APScheduler in the backend, or a cron job hitting an endpoint) will compile the week's logs and send an HTML summary to `REPORT_EMAIL`.

## Production Deployment Guide

### HTTPS with Nginx Reverse Proxy
A sample `nginx.conf` is provided. Copy it to `/etc/nginx/sites-available/foodscanner`, edit domain names, setup Certbot for SSL, and link to `sites-enabled`.

### Systemd Service Files
You can manage Docker Compose via systemd to start on boot. Create `/etc/systemd/system/foodscanner.service`:
```ini
[Unit]
Description=FoodScanner Docker Compose
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/home/vlsi/foodscanner
ExecStart=/usr/bin/docker compose -f docker-compose.yml up -d
ExecStop=/usr/bin/docker compose -f docker-compose.yml down

[Install]
WantedBy=multi-user.target
```

### Backup Strategy
Run `scripts/backup.sh` via cron (e.g., daily at 2 AM) to snapshot the SQLite database and uploads folder to a safe directory or cloud storage.

## Project Structure
```
foodscanner/
├── backend/          # FastAPI backend
├── frontend/         # Next.js React UI
├── inference/        # PyTorch model service
├── data/             # SQLite DB location
├── uploads/          # Saved images (if retention is enabled)
├── scripts/          # Ops scripts
├── docker-compose*   # Compose configurations
└── nginx.conf        # Proxy configuration
```

## Contributing Guidelines
1. Fork the repo and create a branch.
2. Ensure code passes linters (Ruff/Black for Python, ESLint for Next.js).
3. Submit a Pull Request.

## License
MIT License.
