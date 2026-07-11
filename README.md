<div align="center">

# 🛡️ AI-Powered Network Intrusion Detection System

**Enterprise-grade cybersecurity platform with ML-based threat detection, real-time monitoring, and SOC dashboard**

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61DAFB?style=flat&logo=react&logoColor=black)](https://reactjs.org)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?style=flat&logo=typescript&logoColor=white)](https://typescriptlang.org)
[![TailwindCSS](https://img.shields.io/badge/Tailwind-3-06B6D4?style=flat&logo=tailwindcss&logoColor=white)](https://tailwindcss.com)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=flat&logo=docker&logoColor=white)](https://docker.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

---

## 🚀 Features

- **🤖 ML-Powered Detection** — Random Forest, XGBoost, LightGBM, Neural Network trained on NSL-KDD dataset
- **📊 SOC Dashboard** — 6 stat cards, 4 interactive charts, real-time alerts table
- **⚡ Real-Time Monitoring** — WebSocket-powered live threat feed with auto-refresh
- **🔴 Instant Alerts** — Critical alert notifications with severity classification
- **🎯 MITRE ATT&CK Mapping** — Attack techniques mapped to the ATT&CK framework
- **📁 PCAP Analysis** — Upload and analyze network capture files
- **🔐 Authentication & RBAC** — JWT-based auth with Admin/Analyst/Viewer roles
- **📈 Analytics** — Daily trends, hourly rates, attack distributions, protocol analysis
- **📋 Export** — CSV and PDF report generation
- **🐳 Docker Ready** — One-command deployment with Docker Compose

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                        Nginx (Reverse Proxy)                  │
│              Port 80 → Frontend / API / WebSocket             │
├──────────────────────┬───────────────────────────────────────┤
│     Frontend         │              Backend                   │
│                      │                                        │
│  React + TypeScript  │  FastAPI + Uvicorn                     │
│  Tailwind CSS        │  SQLAlchemy (async)                    │
│  Recharts            │  JWT Auth + RBAC                       │
│  Framer Motion       │  WebSocket Broadcasting                │
│  Zustand             │  Traffic Simulator                     │
│  React Router        │                                        │
│                      │  ┌─────────────────┐                   │
│  Port 5173 (dev)     │  │   ML Engine     │                   │
│                      │  │  scikit-learn   │                   │
│                      │  │  XGBoost        │                   │
│                      │  │  NSL-KDD data   │                   │
│                      │  └─────────────────┘                   │
│                      │                                        │
│                      │  Port 8000                             │
├──────────────────────┴───────────────────────────────────────┤
│              SQLite (dev) / PostgreSQL (prod)                  │
└──────────────────────────────────────────────────────────────┘
```

---

## ⚡ Quick Start

### Prerequisites

- **Python 3.11+** and **Node.js 18+**
- (Optional) Docker & Docker Compose

### Method 1: Local Development

```bash
# 1. Clone the repository
git clone https://github.com/your-username/nids.git
cd nids

# 2. Set up the backend
pip install -r backend/requirements.txt

# 3. Download NSL-KDD dataset (place in backend/data/)
#    KDDTrain+.txt and KDDTest+.txt

# 4. Train the ML model
python -m backend.ml.train

# 5. Start the backend server
uvicorn backend.app.main:app --reload

# 6. Set up the frontend (new terminal)
cd frontend
npm install
npm run dev

# 7. Open http://localhost:5173
#    Login: admin / admin123
```

### Method 2: Docker Compose

```bash
docker-compose up --build
# Open http://localhost
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/login` | Authenticate and get JWT token |
| POST | `/api/auth/register` | Register new user (admin only) |
| GET | `/api/auth/me` | Get current user profile |
| POST | `/api/predict` | Run ML prediction on features |
| POST | `/api/upload-pcap` | Upload PCAP file for analysis |
| GET | `/api/alerts` | Get paginated alerts (filterable) |
| GET | `/api/statistics` | Dashboard statistics |
| GET | `/api/history` | Prediction history logs |
| GET | `/api/metrics` | ML model performance metrics |
| GET | `/api/health` | System health check |
| GET | `/api/users/` | List users (admin only) |
| WS | `/ws/alerts` | Real-time alert stream |

Full interactive API docs: `http://localhost:8000/docs`

---

## 🧠 Machine Learning

### Dataset: NSL-KDD
- **41 features** per network connection
- **5 attack categories**: Normal, DoS, Probe, R2L, U2R
- Industry-standard intrusion detection benchmark

### Models Trained
| Model | Always Available | Notes |
|-------|-----------------|-------|
| Random Forest | ✅ | Primary model via scikit-learn |
| XGBoost | If installed | `pip install xgboost` |
| LightGBM | If installed | `pip install lightgbm` |
| Neural Network | If installed | `pip install torch` |

### Auto-Selection
The training pipeline automatically:
1. Loads and preprocesses NSL-KDD data
2. Trains all available models
3. Evaluates using Accuracy, Precision, Recall, F1
4. Generates confusion matrices and ROC curves
5. Selects the best model by F1 score (macro)
6. Saves to `backend/ml/saved_models/`

---

## 📂 Project Structure

```
├── backend/
│   ├── app/
│   │   ├── api/          # FastAPI route handlers
│   │   ├── models/       # SQLAlchemy ORM models
│   │   ├── schemas/      # Pydantic validation schemas
│   │   ├── services/     # Business logic layer
│   │   ├── core/         # Security, middleware
│   │   ├── utils/        # Constants, logger
│   │   ├── config.py     # Pydantic settings
│   │   ├── database.py   # Async SQLAlchemy setup
│   │   └── main.py       # FastAPI app entry point
│   ├── ml/
│   │   ├── models/       # Model trainers (RF, XGB, etc.)
│   │   ├── saved_models/ # Trained model artifacts
│   │   ├── data_loader.py
│   │   ├── feature_engineering.py
│   │   ├── evaluation.py
│   │   ├── model_selector.py
│   │   └── train.py      # Training orchestrator
│   └── data/             # NSL-KDD dataset files
├── frontend/
│   └── src/
│       ├── components/   # Layout, UI, Charts
│       ├── pages/        # 10 application pages
│       ├── hooks/        # WebSocket, auth hooks
│       ├── services/     # API service layer
│       ├── store/        # Zustand state management
│       ├── types/        # TypeScript types
│       └── utils/        # Formatters, constants
├── nginx/                # Reverse proxy config
├── docker-compose.yml
└── .github/workflows/    # CI/CD pipeline
```

---

## 🔐 Default Credentials

| Username | Password | Role |
|----------|----------|------|
| admin | admin123 | Administrator |

⚠️ **Change these in production** via environment variables.

---

## 🛠️ Troubleshooting

| Issue | Solution |
|-------|----------|
| Model not loaded | Run `python -m backend.ml.train` first |
| No dataset files | Download NSL-KDD and place in `backend/data/` |
| CORS errors | Check `CORS_ORIGINS` in backend config |
| WebSocket not connecting | Ensure backend is running on port 8000 |
| Import errors | Run from project root directory |

---

## 📄 License

MIT License — see [LICENSE](LICENSE)

---

<div align="center">

**Built for portfolio demonstration and cybersecurity education**

</div>
