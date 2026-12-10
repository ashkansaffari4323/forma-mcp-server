FROM node:22-bookworm-slim

ENV NODE_ENV=production \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TAKEOFF_PYTHON=/opt/takeoff-venv/bin/python

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 python3-venv python3-pip ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY package*.json ./
RUN npm ci --omit=dev
COPY requirements-takeoff.txt ./
RUN python3 -m venv /opt/takeoff-venv \
    && /opt/takeoff-venv/bin/python -m pip install --no-cache-dir -r requirements-takeoff.txt
COPY . .
RUN node --check server.js \
    && /opt/takeoff-venv/bin/python -c "import fitz, cv2, numpy, openpyxl; print('Takeoff dependencies OK')"

EXPOSE 10000
CMD ["node", "server.js"]
