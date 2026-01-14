# 🛡️ Smart Face Recognition & Attendance System

![Python](https://img.shields.io/badge/Python-3.10-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green)
![Docker](https://img.shields.io/badge/Docker-Containerized-blue)
![License](https://img.shields.io/badge/License-MIT-purple)

A robust, enterprise-grade attendance system leveraging Computer Vision and AI. It features real-time **Face Recognition**, **Liveness Detection** (Anti-Spoofing), and an interactive **Analytics Dashboard**.

## 🌟 Key Features
- **Face Recognition Engine:** Powered by **DeepFace (ArcFace)** for high-accuracy identity verification.
- **Anti-Spoofing Security:** **MediaPipe**-based liveness detection prevents photo/video attacks.
- **Smart Analytics:** Interactive dashboard showing attendance trends, late arrivals, and peak hours.
- **Backend API:** High-performance **FastAPI** server with SQLite database.
- **Dockerized:** Fully containerized for "Write Once, Run Anywhere" deployment.

## 🏗️ Tech Stack
- **AI/ML:** DeepFace, MediaPipe, OpenCV, TensorFlow
- **Backend:** FastAPI, SQLAlchemy, Pydantic
- **Frontend:** Streamlit, Plotly
- **Database:** SQLite (Dev) / PostgreSQL (Prod ready)
- **DevOps:** Docker, Docker Compose

---

## 🚀 Quick Start (Docker)

The fastest way to run the application is via Docker.

**1. Build the Image**
```bash
docker build -t smart-attendance .