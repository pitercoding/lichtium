# syntax=docker/dockerfile:1

# Local development image; production is built by Vercel.

FROM node:22-alpine AS deps

WORKDIR /app

# Installed in their own layer so code changes reuse the cache.
COPY package.json package-lock.json ./
RUN npm ci


FROM node:22-alpine AS build

WORKDIR /app

# Makes next.config.ts emit a self-contained server.
ENV NEXT_OUTPUT=standalone
ENV NEXT_TELEMETRY_DISABLED=1

COPY --from=deps /app/node_modules ./node_modules
COPY . .
RUN npm run build


FROM node:22-alpine

WORKDIR /app

RUN adduser -D -H -u 10001 app

ENV NODE_ENV=production
ENV NEXT_TELEMETRY_DISABLED=1
ENV PORT=3000
# Docker sets HOSTNAME to the container id, and the server would listen only there.
ENV HOSTNAME=0.0.0.0

COPY --from=build --chown=app:app /app/public ./public
COPY --from=build --chown=app:app /app/.next/standalone ./
COPY --from=build --chown=app:app /app/.next/static ./.next/static

USER app

EXPOSE 3000

CMD ["node", "server.js"]
