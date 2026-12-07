# Face Recognition & Attendance System

A FastAPI-based **Face Recognition and Attendance Management System** with JWT authentication, role-based authorization, PostgreSQL + `pgvector` face embedding storage, InsightFace recognition, and a LangChain-powered AI agent for querying attendance and person data.

## Features

- **Face Recognition (`InsightFace` + `ONNX Runtime`):** Extracts 512-dimensional face embeddings and matches faces using cosine similarity in PostgreSQL (`pgvector`).
- **Person Management:** Register persons with profile images, list, view, update, and delete records.
- **Attendance Tracking:** Mark attendance via face recognition (`/attendance/entry`), view today's attendance, filter all records, or check personal/person-specific attendance.
- **Authentication & RBAC:** JWT-based login (`/auth/login`), admin creation (`/auth/create-admin`), and role-based access control.
- **AI Agent (`/agent/chat`):** Natural language assistant powered by LangChain supporting **Gemini**, **Groq**, and **OpenRouter**.

## Tech Stack

- **Backend:** FastAPI, Uvicorn
- **Database:** PostgreSQL, SQLAlchemy, `pgvector`
- **Face Recognition:** InsightFace, OpenCV, NumPy, ONNX Runtime
- **Auth & Security:** PyJWT, bcrypt, python-dotenv
- **AI Agent:** LangChain (`langchain-google-genai`, `langchain-groq`, `langchain-openai`)

## Project Structure

```text
├── app/
│   ├── agent/          # LangChain agent, tools, and LLM providers
│   ├── database/       # SQLAlchemy engine, session, and models
│   ├── routers/        # API route handlers (auth, persons, recognition, attendance, agent)
│   ├── services/       # Face embedding & recognition services
│   ├── utils/          # Auth helpers & configuration
│   └── main.py         # FastAPI app entry point & default admin initialization
├── images/
│   └── registered/     # Registered face images directory
├── .env.example        # Environment variables template
├── .gitignore
└── requirements.txt
```

## Setup & Installation

### 1. Clone the repository

```bash
git clone https://github.com/abhi04110/Face-recognition-attendance.git
cd Face-recognition-attendance
```

### 2. Create and activate a virtual environment

```bash
python -m venv env
# Windows (PowerShell)
.\env\Scripts\Activate.ps1
# Linux / macOS
source env/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` and fill in your database credentials, secret key, and API keys:

```bash
cp .env.example .env
```

Make sure PostgreSQL is running with the `pgvector` extension enabled in your target database:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

### 5. Run the application

```bash
uvicorn app.main:app --reload
```

Once running, open the interactive API documentation at:
- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

## API Endpoints

| Group | Prefix | Endpoints |
| --- | --- | --- |
| Health | `/` | `GET /` |
| Auth | `/auth` | `POST /auth/login`, `POST /auth/create-admin`, `GET /auth/me` |
| Persons | `/persons` | `POST /persons/register`, `GET /persons/`, `GET /persons/{person_id}`, `PUT /persons/{person_id}`, `DELETE /persons/{person_id}` |
| Recognition | `/recognition` | `POST /recognition/recognize` |
| Attendance | `/attendance` | `POST /attendance/entry`, `GET /attendance/today`, `GET /attendance/`, `GET /attendance/my-attendance`, `GET /attendance/person/{person_id}` |
| AI Agent | `/agent` | `POST /agent/chat` |
