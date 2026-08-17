# =============================================================================
# vFinder — Frontend Dockerfile
# =============================================================================

FROM node:20-alpine AS base

WORKDIR /app/frontend

# ── Dependencies ──────────────────────────────────────────────────────────────
COPY frontend/package*.json ./
RUN npm ci

# ── Application code ──────────────────────────────────────────────────────────
COPY frontend/ ./

EXPOSE 5173

CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
