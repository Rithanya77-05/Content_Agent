# ✨ AI Content Agent
### Autonomous Content Studio powered by 7 Specialized AI Agents

> From product understanding to platform-ready content — an intelligent multi-agent workflow designed to make content creation more strategic, structured, and efficient.

<p align="center">
  <img src="https://img.shields.io/badge/AI-Multi--Agent-blueviolet?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Agents-7-blue?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Backend-FastAPI-009688?style=for-the-badge&logo=fastapi" />
  <img src="https://img.shields.io/badge/Frontend-React-61DAFB?style=for-the-badge&logo=react" />
  <img src="https://img.shields.io/badge/Language-Python-yellow?style=for-the-badge&logo=python" />
</p>

---

## 🚀 Overview

**AI Content Agent** is an AI-powered content creation platform that uses a coordinated team of specialized agents to turn product information into meaningful, audience-focused digital content.

Instead of relying on a single AI prompt, the system follows a structured workflow where each agent contributes a specific capability — from understanding the product and researching trends to planning, creating, and optimizing content.

The agents operate through a sequential pipeline and share context, allowing each stage to build upon the work of the previous one.

## 🧠 Meet the 7 AI Agents

| Agent | Responsibility |
|---|---|
| 🔍 Content Understanding | Extracts key product facts, features, and value propositions |
| 🎯 Audience Strategy | Identifies the target audience, their needs, and messaging direction |
| 📈 Trend Research | Supports content strategy with trend and keyword research |
| 🗓️ Content Planner | Develops campaign plans and structured content outlines |
| ✍️ Content Creator | Generates platform-specific content |
| 🔎 SEO Optimizer | Improves SEO, readability, and content quality |
| 🎨 Visual Brief | Creates visual design guidance and image-generation prompts |

### 🔄 How It Works

```text
        Product Information
                │
                ▼
     ┌─────────────────────┐
     │ Content Understanding│
     └──────────┬──────────┘
                ▼
     ┌─────────────────────┐
     │   Audience Strategy │
     └──────────┬──────────┘
                ▼
     ┌─────────────────────┐
     │    Trend Research  │
     └──────────┬──────────┘
                ▼
     ┌─────────────────────┐
     │    Content Planner │
     └──────────┬──────────┘
                ▼
     ┌─────────────────────┐
     │   Content Creator  │
     └──────────┬──────────┘
                ▼
     ┌─────────────────────┐
     │    SEO Optimizer   │
     └──────────┬──────────┘
                ▼
     ┌─────────────────────┐
     │     Visual Brief   │
     └──────────┬──────────┘
                ▼
       AI-Generated Content
```

## ✨ Key Features

- **Multi-Agent Architecture** — 7 specialized agents collaborate through a structured pipeline.
- **Context-Aware Workflow** — Each stage builds on the information generated earlier.
- **Audience-Focused Strategy** — Content direction is shaped around target audiences and their needs.
- **Platform-Specific Content** — Generates content tailored to different digital platforms.
- **SEO and Readability Optimization** — Refines content for clarity, discoverability, and readability.
- **Visual Content Guidance** — Produces creative direction and prompts for visual assets.
- **Full-Stack Application** — A React frontend connected to a FastAPI backend.
- **Modular Design** — Agent responsibilities and orchestration are organized for maintainability.

## 🏗️ Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI |
| AI Integration | Groq |
| API Documentation | FastAPI / Swagger UI |
| Testing | Pytest, frontend testing and build tools |

## 📂 Project Structure

```text
AI-Content-Agent/
│
├── backend/
│   ├── app/
│   │   ├── agents/       # Specialized AI agents
│   │   ├── services/     # Core services
│   │   ├── api/          # API routes
│   │   └── main.py       # Backend entry point
│   ├── tests/            # Backend tests
│   └── requirements.txt
│
├── frontend/
│   ├── src/              # React application
│   ├── public/            # Static assets
│   └── package.json
│
├── .env.example           # Environment configuration template
├── README.md
└── DEPLOYMENT.md
```

## ⚙️ Getting Started

### Prerequisites

- Python 3.12+
- Node.js and npm
- Git
- A Groq API key

### 1. Clone the Repository

```bash
git clone https://github.com/Rithanya77-05/Content_Agent.git
cd Content_Agent
```

### 2. Configure Environment Variables

Use the provided `.env.example` file as a reference to configure the required environment variables.

Keep your API keys private. Never commit your actual `.env` files or secret credentials.

### 3. Start the Backend

Open a terminal:

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Start the API server:

```powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Backend API:

- API: `http://127.0.0.1:8000`
- Swagger Documentation: `http://127.0.0.1:8000/docs`
- Health Check: `http://127.0.0.1:8000/health`

### 4. Start the Frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the local frontend URL shown in your terminal.

## 🧪 Testing

The project includes backend tests and frontend validation tools.

Backend:

```powershell
cd backend
pytest
```

Frontend:

```powershell
cd frontend
npm run build
```

## 💡 Why Multi-Agent AI?

Traditional content generation often depends on a single prompt that attempts to handle every task at once.

This project explores a different approach: **divide the content creation process into specialized responsibilities and coordinate them through a shared workflow.**

The result is a more structured approach to content generation, where strategy, planning, creation, optimization, and visual direction each have a dedicated role.

## 🔮 Future Enhancements

- Advanced agent collaboration and workflow control
- More content platforms and output formats
- Improved research and source-grounding capabilities
- Content history and campaign management
- Analytics-driven content recommendations
- Deployment as a scalable cloud application

## 👩‍💻 Author

**Rithanya S**  
B.E. Computer Science and Engineering — AI & ML

Sri Eshwar College of Engineering

GitHub: [@Rithanya77-05](https://github.com/Rithanya77-05)

---

<p align="center">
  <b>Built with curiosity, collaboration, and a passion for intelligent AI systems. 🚀</b>
</p>
