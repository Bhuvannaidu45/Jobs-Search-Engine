# AI Job Matching Application 🎯

A production-ready AI-powered job matching platform that intelligently matches candidates with relevant job opportunities based on their resume and preferences.

## ✨ Features

- **Smart Resume Parsing**: Upload PDF or DOCX resumes to extract candidate data using **GPT-4o**.
- **Interactive Role Selection**: Candidates can specify preferred job titles for tailored results.
- **Intelligent Job Discovery**: Real-time job search using **SerpAPI (Google Jobs)** for comprehensive market data.
- **Dynamic Experience-Level Matching**: Automatically maps candidate experience to appropriate seniority:
  - **0-2 Years**: Entry Level
  - **2-5 Years**: Mid Level
  - **5+ Years**: Senior (covers Senior, Staff, Principal, Architect roles)
- **Direct Apply Links**: Automatically finds direct application links (LinkedIn, Greenhouse, Lever, etc.) instead of generic search pages.
- **Premium UI/UX**: Modern, dark-themed interface with smooth animations and engaging loading states.
- **Global & Remote Search**: Intelligent handling of remote work preferences and country-specific job searches.

## 🏗️ Architecture

```
Jobs_Finder_Agent/
├── backend/                 # FastAPI Python backend
│   ├── app/
│   │   ├── main.py         # FastAPI application entry
│   │   ├── config.py       # Pydantic settings & env management
│   │   ├── models.py       # Pydantic data models
│   │   ├── api/
│   │   │   └── routes.py   # API endpoints
│   │   ├── services/
│   │   │   ├── resume_parser.py       # LLM resume parsing
│   │   │   └── job_discovery.py       # SerpAPI Job search & matching logic
│   │   └── storage/
│   │       └── memory_store.py        # In-memory session storage
│   ├── start_backend.bat    # Helper script for easy startup
│   └── requirements.txt
│
├── frontend/               # Next.js React frontend
│   ├── app/
│   │   ├── page.js         # Main application flow
│   │   ├── page.module.css # Page-specific styles
│   │   ├── layout.js       # Root layout
│   │   └── globals.css     # Premium dark theme
│   ├── components/
│   │   ├── ResumeUpload.js       # File upload component
│   │   ├── ResumeUpload.module.css
│   │   ├── RoleSelection.js      # User role preference input
│   │   ├── RoleSelection.module.css
│   │   ├── LoadingStates.js      # Animated UI states
│   │   ├── LoadingStates.module.css
│   │   ├── JobCard.js            # Job display card
│   │   ├── JobCard.module.css
│   │   ├── JobResults.js         # Results container
│   │   └── JobResults.module.css
│   └── lib/
│       └── api.js               # API client
│
└── .env                   # Environment variables (API keys)
```

## 🚀 Getting Started

### Prerequisites

- **Python 3.12+** (Recommended)
- **Node.js 18+** (For frontend)
- **OpenAI API Key** - Get from [OpenAI Platform](https://platform.openai.com/)
- **SerpAPI Key** - Get from [SerpAPI](https://serpapi.com/) (Google Jobs Engine)

### 1. Environment Setup

Create a `.env` file in `backend/` directory with your API keys:

```env
OPENAI_API_KEY=your_openai_api_key_here
SERPAPI_API_KEY=your_serpapi_api_key_here
MODEL_NAME=gpt-4o
MAX_FILE_SIZE_MB=10
```

### 2. Backend Setup

You can use the helper script or manual setup.

**Option A: Helper Script (Recommended for Windows)**
```bash
cd backend
start_backend.bat
```

**Option B: Manual Setup**
```bash
# Navigate to backend directory
cd backend

# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the server
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The backend API will be available at `http://localhost:8000`
- API Documentation: `http://localhost:8000/docs`

### 3. Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Run the development server
npm run dev
```

The frontend will be available at `http://localhost:3000`

## 📖 Main User Flow

1. **Upload Resume**: User uploads a resume (PDF/DOCX).
2. **Analysis**: AI analyzes skills, experience years, and seniority.
3. **Role Selection**: User inputs up to 3 preferred job roles (e.g., "AI Engineer", "Gen AI Developer").
4. **Search**: Backend queries Google Jobs via SerpAPI using refined queries (e.g., `Senior (AI Engineer OR Gen AI Developer)`).
5. **Matching**: GPT-4o filters results using full job descriptions (up to 4000 characters per job) to ensure strict experience match and relevance.
6. **Results**: User sees a curated list of jobs with direct "Apply Now" links.

## 🔧 Tech Stack

| Layer | Technology |
|-------|------------|
| **Backend** | FastAPI, Python 3.12, Pydantic, Uvicorn |
| **AI/ML** | OpenAI GPT-4o (Parsing & Matching) |
| **Search** | SerpAPI (Google Jobs Engine) |
| **Frontend** | Next.js 14, React, CSS Modules |
| **Styling** | Premium Dark Theme |

## 📦 Dependencies

**Backend (Python)**
- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `openai` - GPT-4o integration
- `google-search-results` - SerpAPI client
- `PyPDF2` - PDF parsing
- `python-docx` - DOCX parsing
- `pydantic` - Data validation
- `python-dotenv` - Environment management

**Frontend (Node.js)**
- `next` - React framework
- `react` - UI library

## 🐛 Troubleshooting

- **SerpAPI Results Low**: The search query is optimized for quality. Ensure your `SERPAPI_API_KEY` has credits.
- **"MemoryStore" Error**: Restart the backend if you see session errors; exact matches rely on in-memory storage.
- **Redirects to Google**: The app prioritizes direct links. If a job only has a Google share link, it will use that as a fallback.
- **Pagination Error**: The app uses `next_page_token` for SerpAPI pagination (Google deprecated the `start` parameter).

## 📝 Notes

- Data is stored in-memory and will be cleared on backend restart.
- Job search may take 10-15 seconds for deep analysis and matching.
- "Remote" jobs are automatically handled based on user location preference.
- Job descriptions are analyzed with up to 4000 characters to ensure the LLM sees requirements and experience details.

---
Built with ❤️ using OpenAI and SerpAPI
