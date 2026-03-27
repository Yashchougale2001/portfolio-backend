# Yash Chougale — AI-Native Portfolio Backend

## Quick Start

### 1. Clone & Configure

```bash
git clone <repo-url>
cd backend
cp .env.example .env
# Edit .env with your credentials
2. Run with Docker (Recommended)
Bash

docker-compose up --build
Backend available at: http://localhost:8000
API docs at: http://localhost:8000/docs

3. Run Locally (Without Docker)
Bash

# Start PostgreSQL (ensure it's running on port 5432)

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Seed database
python scripts/seed.py

# Start server
uvicorn app.main:app --reload --port 8000
4. Run Tests
Bash

pip install pytest pytest-asyncio httpx aiosqlite
pytest tests/ -v
API Endpoints
Method	Endpoint	Auth	Description
GET	/api/v1/health	No	Health check
POST	/api/v1/auth/login	No	Admin login
GET	/api/v1/auth/me	JWT	Current user info
GET	/api/v1/projects	No	List projects
GET	/api/v1/projects/{slug}	No	Get project by slug
GET	/api/v1/blogs	No	List published blog posts
GET	/api/v1/blogs/{slug}	No	Get blog post by slug
POST	/api/v1/chatbot/query	No	Ask AI chatbot
GET	/api/v1/github/stats	No	GitHub statistics
GET	/api/v1/github/repos	No	GitHub repositories
GET	/api/v1/resume	No	Get resume data
POST	/api/v1/contact	No	Send contact message
POST	/api/v1/terminal/command	No	Execute terminal command
POST	/api/v1/analytics/track	No	Track analytics event
POST	/api/v1/admin/projects	Admin	Create project
PUT	/api/v1/admin/projects/{id}	Admin	Update project
DELETE	/api/v1/admin/projects/{id}	Admin	Delete project
POST	/api/v1/admin/blogs	Admin	Create blog post
PUT	/api/v1/admin/blogs/{id}	Admin	Update blog post
DELETE	/api/v1/admin/blogs/{id}	Admin	Delete blog post
GET	/api/v1/admin/analytics	Admin	Analytics dashboard
PUT	/api/v1/admin/resume	Admin	Update resume
GET	/api/v1/admin/chatbot/documents	Admin	List chatbot documents
POST	/api/v1/admin/chatbot/documents	Admin	Add chatbot document
DELETE	/api/v1/admin/chatbot/documents/{id}	Admin	Delete chatbot document
POST	/api/v1/admin/chatbot/rebuild-index	Admin	Rebuild RAG index
GET	/api/v1/admin/messages	Admin	List contact messages
PUT	/api/v1/admin/messages/{id}/read	Admin	Mark message as read
text


---

## Architecture Decisions & What Makes This Stand Out
┌────────────────────────────────────────────────────────────────────┐
│ WHY THIS BACKEND IMPRESSES │
├────────────────────────────────────────────────────────────────────┤
│ │
│ 1. PRODUCTION ARCHITECTURE │
│ • Layered: Endpoints → Services → Models (not monolithic) │
│ • Async everywhere — non-blocking I/O │
│ • API versioning (/api/v1/) — future-proof │
│ • Proper dependency injection │
│ │
│ 2. AI-NATIVE DESIGN │
│ • LangGraph pipeline with conditional routing │
│ • RAG with ChromaDB + HuggingFace embeddings (free) │
│ • Query classification → retrieval → generation │
│ • Auto-indexes all portfolio content │
│ │
│ 3. DEVELOPER EXPERIENCE │
│ • Interactive terminal mode (ls, cat, whoami) │
│ • Auto-generated API docs (Swagger) │
│ • One-command Docker setup │
│ • Database seeding with real profile data │
│ │
│ 4. SECURITY │
│ • JWT authentication with role-based access │
│ • bcrypt password hashing │
│ • Rate limiting per IP │
│ • CORS whitelist │
│ │
│ 5. OBSERVABILITY │
│ • Auto analytics via middleware │
│ • Structured logging with Loguru │
│ • Admin dashboard with aggregated metrics │
│ │
│ 6. COST: $0 │
│ • Groq free tier for LLM │
│ • Local embeddings (sentence-transformers) │
│ • ChromaDB in-process (no separate server) │
│ • Deploy on Render/Railway free tier │
│ │
└────────────────────────────────────────────────────────────────────┘
npx neonctl@latest init
```
