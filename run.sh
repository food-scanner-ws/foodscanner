#!/usr/bin/env bash
set -e

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
LOG_DIR="$PROJECT_DIR/logs"
mkdir -p "$LOG_DIR"

# Colors
GREEN='\033[0;32m'
CYAN='\033[0;36m'
NC='\033[0m'

echo -e "${CYAN}🍽  FoodScanner — Starting all services...${NC}"
echo "Logs → $LOG_DIR/"

# Cleanup background processes on exit
cleanup() {
    echo ""
    echo -e "${CYAN}Shutting down all services...${NC}"
    kill $PID_INFERENCE $PID_BACKEND $PID_FRONTEND 2>/dev/null
    wait $PID_INFERENCE $PID_BACKEND $PID_FRONTEND 2>/dev/null
    echo -e "${GREEN}All services stopped.${NC}"
}
trap cleanup EXIT INT TERM

# 1. Inference service (port 8001)
echo -e "${GREEN}[1/3] Starting inference service on :8001${NC}"
cd "$PROJECT_DIR/inference"
pip3 install -q -r requirements.txt 2>/dev/null
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8001 2>&1 | tee "$LOG_DIR/inference.log" &
PID_INFERENCE=$!

# 2. Backend (port 8000)
echo -e "${GREEN}[2/3] Starting backend on :8000${NC}"
cd "$PROJECT_DIR/backend"
pip3 install -q -r requirements.txt 2>/dev/null
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 2>&1 | tee "$LOG_DIR/backend.log" &
PID_BACKEND=$!

# 3. Frontend (port 3000)
echo -e "${GREEN}[3/3] Starting frontend on :3000${NC}"
cd "$PROJECT_DIR/frontend"
npm install --silent 2>/dev/null
npm run dev 2>&1 | tee "$LOG_DIR/frontend.log" &
PID_FRONTEND=$!

echo ""
echo -e "${CYAN}═══════════════════════════════════════════${NC}"
echo -e "${GREEN}  FoodScanner is running!${NC}"
echo -e "  Frontend:  http://localhost:3000"
echo -e "  Backend:   http://localhost:8000"
echo -e "  Inference: http://localhost:8001"
echo -e "  API docs:  http://localhost:8000/docs"
echo -e ""
echo -e "  Logs:      $LOG_DIR/"
echo -e "${CYAN}═══════════════════════════════════════════${NC}"
echo -e "  Press Ctrl+C to stop all services."
echo ""

wait
