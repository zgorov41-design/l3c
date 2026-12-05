#!/usr/bin/env bash
PROJ_DIR="/opt/l3c"
cd "$PROJ_DIR" || { echo "Not find: $PROJ_DIR"; exit 1; }
exec python3 "$PROJ_DIR/main.py"
