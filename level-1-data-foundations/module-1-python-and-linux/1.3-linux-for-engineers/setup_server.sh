#!/usr/bin/env bash
# ==================================================
# setup_server.sh - Idempotent Linux Server Setup
# Usage:
#   mkdir -p ~/linux-capstone && cd ~/linux-capstone
#   chmod +x ~/linux-capstone/setup_server.sh
#   sudo ./setup_server.sh
# ==================================================
set -euo pipefail

echo ""
echo "=================================================="
echo "  LINUX SERVER SETUP SCRIPT"
echo "=================================================="

echo ""
echo "[Step 1] Creating directory structure..."
APP_DIR="/tmp/myservice"
mkdir -p "$APP_DIR/logs"
echo "  -> OK: $APP_DIR/logs"

echo ""
echo "[Step 2] Checking/creating service user 'appservice'..."
SERVICE_USER="appservice"
if id "$SERVICE_USER" &>/dev/null; then
  echo "  -> OK: User $SERVICE_USER already exists"
else
  useradd --system --no-create-home --shell /usr/sbin/nologin "$SERVICE_USER"
  echo "  -> OK: Created service user $SERVICE_USER"
fi

echo ""
echo "[Step 3] Locking ownership and permissions (750)..."
chown -R "$SERVICE_USER:$SERVICE_USER" "$APP_DIR"
chmod 750 "$APP_DIR" "$APP_DIR/logs"
echo "  -> OK: Owned by $SERVICE_USER:$SERVICE_USER (mode 750)"

echo ""
echo "[Step 4] Saving environment variables..."
ENV_FILE="/etc/profile.d/myservice.sh"
cat << ENV_EOF > "$ENV_FILE"
export APP_HOME="$APP_DIR"
export APP_ENV="production"
ENV_EOF
echo "  -> OK: Saved to $ENV_FILE"

echo ""
echo "=================================================="
echo "  SERVER HEALTH CHECK"
echo "=================================================="

echo ""
echo "[Disk Usage]"
df -h /

echo ""
echo "[Memory Usage]"
free -h

echo ""
echo "[Top 5 Processes by Memory]"
ps -eo pid,user,%mem,%cpu,comm --sort=-%mem | head -n 6
echo ""
