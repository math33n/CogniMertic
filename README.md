# CogniMetric — Cloud-Synced General IQ & Multiple Intelligences Platform

A full-stack **Python + Django 5 + PostgreSQL 16 + Chart.js** web application where anyone can take a 36-question, 9-category IQ assessment and compare results on a **shared, cloud-synced public leaderboard** in real time.

## Cloud Deployment (Public Shared Leaderboard in 2 Minutes)
### Option 1: Render (One-Click Blueprint with Managed PostgreSQL)
1. Push this folder to a GitHub repository.
2. On [Render](https://render.com), click **New -> Blueprint** and select your repo.
3. Render reads `render.yaml`, provisions a managed PostgreSQL database (`cognimetric-pg`), runs `migrate` + `seed_questions`, and launches your public `https://<your-app>.onrender.com` URL.
4. Every test-taker who opens your URL—or connects the standalone HTML preview via **Cloud Sync**—automatically saves and views results on the shared cloud leaderboard.

### Option 2: Railway / Fly.io + Neon or Supabase PostgreSQL
Set `DATABASE_URL=postgresql://...`, `DJANGO_SECRET_KEY=<random>`, and `DJANGO_DEBUG=False`, then deploy using the included `Procfile` or `Dockerfile`.

## Local Quick Start (Docker Compose)
```bash
docker compose up --build
```
