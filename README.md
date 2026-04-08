# 🚀 Prospector Web AI

> **Automate your outbound sales pipeline.** Find local businesses without a web presence, enrich their data with AI, generate personalized web demos, and automate outreach — all from one place.

[![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111+-green?logo=fastapi)](https://fastapi.tiangolo.com)
[![Next.js](https://img.shields.io/badge/Next.js-14.2+-black?logo=next.js)](https://nextjs.org)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.4+-blue?logo=typescript)](https://www.typescriptlang.org)
[![Supabase](https://img.shields.io/badge/Supabase-PostgreSQL-green?logo=supabase)](https://supabase.com)
[![License](https://img.shields.io/badge/License-MIT-red)]()

## 🎯 The Problem

Small local businesses (hair salons, restaurants, repair shops, etc.) **lack a professional web presence**, which means:

- They lose potential online customers
- They don’t appear in local searches
- They can’t scale their business efficiently

Web solution sales teams face:

- **Manual prospect search** (very slow)
- **Scattered and incomplete data collection**
- **Custom demo creation** for each client (very time-consuming)
- **Personalized outreach at scale** (almost impossible)

## ✨ The Solution

**Prospector Web AI** automates the **entire pipeline** from prospecting to outreach:

```text
┌──────────────────────────────────────────────────────────────┐
│  🔍 PROSPECTING                                              │
│  Google Maps → Find 100+ businesses without websites in sec │
└──────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────┐
│  🤖 AI ENRICHMENT                                            │
│  Visual analysis + data → Structured prompt for the demo     │
└───────────────────────────────────────────────���──────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────┐
│  🎨 DEMO GENERATION                                          │
│  Claude creates personalized HTML via GitHub Models          │
└──────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────┐
│  📤 DEPLOYMENT                                               │
│  Upload HTML → Deploy as a public URL in seconds             │
└──────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────┐
│  📧 AUTOMATED OUTREACH                                       │
│  AI writes personalized cold email + sends via Resend        │
└──────────────────────────────────────────────────────────────┘
```

## 🎁 Key Features

- **🗂️ Centralized Dashboard** — Manage all your prospects in one interface
- **🔄 End-to-End Flow** — From prospecting to outreach, without leaving the app
- **🤖 AI Enrichment** — Automatic data analysis and prompt generation
- **📊 Smart Search** — Integration with Google Maps Places API (New)
- **🎨 Personalized Demos** — Generate unique visual proposals for each client
- **📧 Automated Emails** — AI writes personalized cold outreach
- **☁️ Cloud Hosting** — Supabase + PostgreSQL + public Storage
- **🔐 Data Security** — Row Level Security to isolate user data
- **⚡ Modern REST API** — Well-documented endpoints for future extensions
- **📱 Responsive Interface** — Works perfectly on desktop and mobile devices

## 🛠️ Technical Architecture

### Tech Stack

| Layer | Technologies |
|------|-------------|
| **Frontend** | Next.js 14 (App Router), TypeScript, Tailwind CSS, Supabase JS SDK |
| **Backend** | Python 3.11, FastAPI, Pydantic v2, async/await |
| **Database** | Supabase (PostgreSQL 15+, RLS, Storage) |
| **AI / LLM** | GitHub Models API with Claude (gpt-4o) |
| **Integrations** | Google Maps Places API, Resend Email API |
| **Authentication** | Supabase Auth (JWT) |

### Architecture Diagram

```text
┌──────────────────────────────────────────────────────────────────┐
│                    🌐 FRONTEND (Next.js)                         │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │ Dashboard | Search | Prospect Detail | Email Sending      │   │
│  └────────────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────┘
                              ↕
                      📡 REST API (HTTP/CORS)
                              ↕
┌──────────────────────────────────────────────────────────────────┐
│                  🔧 BACKEND (FastAPI)                            ��
│  ┌────────────────────────────────────────────────────────────┐   │
│  │ • Prospecting Service (Google Maps)                       │   │
│  │ • Enrichment Service (AI, Image Analysis)                 │   │
│  │ • Web Scraper (Additional data)                           │   │
│  │ • Outreach Service (Email automation)                     │   │
│  └────────────────────────────────────────────────────────────┘   │
└───────────────���──────────────────────────────────────────────────┘
                              ↕
        ┌─────────────────────┼─────────────────────┐
        ↓                     ↓                     ↓
   📦 Supabase         🗺️ Google Maps        💬 GitHub Models
   (PostgreSQL +       (Places API)          (Claude LLM)
    Auth, Storage)
        +               +                       +
   📤 Resend
   (Email API)
```

## 📋 Prerequisites

Before starting, make sure you have:

- **Node.js** 20+ ([download](https://nodejs.org))
- **Python** 3.11+ ([download](https://python.org))
- **Git** ([download](https://git-scm.com))
- A **Supabase account** (free at [supabase.com](https://supabase.com))
- A **Google Maps API Key** with **Places API (New)** enabled
- A **GitHub Personal Access Token** with `models:read` permission (for GitHub Models)
- A **Resend account** with a verified domain ([resend.com](https://resend.com))

## ⚙️ Installation and Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/your-username/prospector-web-ia.git
cd prospector-web-ia
```

### Step 2: Configure Supabase

1. **Create a new project** at [supabase.com](https://supabase.com)
2. **Run the schema:** Go to SQL Editor and paste `supabase/schema.sql`
3. **Create the Storage bucket:**
   - Name: `demos`
   - Access: **Public**
4. **Create a test user** in Authentication → Users
5. **Copy your API keys:**
   - Go to Settings → API
   - Copy: project URL, `anon` key, `service_role` key

### Step 3: Get External API Keys

**Google Maps API Key:**
- Go to [Google Cloud Console](https://console.cloud.google.com/)
- Enable **Places API (New)** ⚠️ (not legacy "Places API")
- Create an API key under Credentials

**GitHub Personal Access Token:**
- Go to [github.com/settings/tokens](https://github.com/settings/tokens)
- Create a new classic token with `models:read` permission

**Resend API Key:**
- Go to [resend.com](https://resend.com)
- Create an API key
- Verify a domain for sending emails

### Step 4: Configure Environment Variables — Backend

```bash
cd backend
cp .env.example .env
```

Edit `.env` with real values:

```env
# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your_anon_key_here
SUPABASE_SERVICE_KEY=your_service_role_key_here

# Google Maps
GOOGLE_MAPS_API_KEY=your_google_maps_key_here

# GitHub Models (AI)
GITHUB_TOKEN=your_github_token_here
GITHUB_MODEL=gpt-4o

# Resend (Email)
RESEND_API_KEY=your_resend_key_here
FROM_EMAIL=noreply@your-domain.com

# CORS
CORS_ORIGINS=http://localhost:3000,https://your-domain.com
```

### Step 5: Configure Environment Variables — Frontend

```bash
cd ../frontend
cp .env.local.example .env.local
```

Edit `.env.local`:

```env
NEXT_PUBLIC_SUPABASE_URL=https://your-project.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_anon_key_here
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Step 6: Install Dependencies

**Backend:**

```bash
cd backend
python -m venv venv

# Windows:
venv\Scripts\activate

# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

**Frontend:**

```bash
cd frontend
npm install
```

## 🚀 Run in Development

Open **two terminals** and run:

**Terminal 1 — Backend (http://localhost:8000):**

```bash
cd backend
# Activate virtual environment if needed
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

uvicorn main:app --reload --port 8000
```

**Terminal 2 — Frontend (http://localhost:3000):**

```bash
cd frontend
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

## 📖 Quick Usage Guide

### 1. **Sign In**
Use the credentials you created in Supabase Auth.

### 2. **Prospecting**
- Enter a business type (e.g., "Italian restaurants")
- Enter a city (e.g., "Barcelona, Spain")
- Click "Start Prospecting"
- The system will find local businesses without a professional website

### 3. **View Prospect Details**
- Click on a prospect in the table
- You will see Google Maps data, photos, visual analysis, etc.

### 4. **Generate AI Prompt**
- On the prospect page, click "Generate AI Prompt"
- The system analyzes the business and creates a detailed demo prompt
- This prompt is ready to copy-paste into Claude

### 5. **Create the Demo**
- Copy the generated prompt
- Paste it into [Claude.ai](https://claude.ai) or VS Code with Claude Extension
- Claude will generate personalized HTML code
- Save the file as `.html`

### 6. **Upload Demo to the Cloud**
- From the prospect page, click "Upload HTML"
- Select the generated file
- It will be automatically deployed as a public URL in Supabase Storage

### 7. **Send Presentation Email**
- Click "Send Presentation Email"
- AI will write a personalized email with the demo link
- It will be sent automatically via Resend

## 📊 Project Structure

```text
prospector-web-ia/
├── backend/                      # REST API (FastAPI)
│   ├── main.py                   # Entry point
│   ├── requirements.txt          # Python dependencies
│   └── app/
│       ├── api/
│       │   └── prospects.py      # Main endpoints
│       ├── core/
│       │   ├── prospecting_service.py      # Google Maps
│       │   ├── enrichment_service.py       # AI analysis
│       │   ├── image_analyzer.py           # Photo analysis
│       │   ├── outreach_service.py         # Automated emails
│       │   └── web_scraper_advanced.py     # Web scraping
│       ├── models/
│       │   └── prospect.py       # Pydantic models
│       ├── config.py             # Configuration
│       └── dependencies.py       # Dependency injection
│
├── frontend/                     # UI (Next.js)
│   ├── package.json              # Node dependencies
│   ├── tailwind.config.ts        # Style configuration
│   ├── tsconfig.json             # TypeScript configuration
│   └── src/
│       ├── app/
│       │   ├── page.tsx          # Home
│       │   ├── layout.tsx        # Global layout
│       │   ├── dashboard/        # Prospect dashboard
│       │   └── login/            # Authentication
│       ├── lib/
│       │   ├── api-client.ts     # HTTP client
│       │   └── supabase/         # Supabase client
│       └── types/
│           └── prospect.ts       # TypeScript types
│
├── supabase/
│   └── schema.sql                # Database schema
│
└── README.md                     # This file
```

## 🔗 API Endpoints

### Health Check
```http
GET /health
```
Checks whether the backend is running.

### Prospecting
```http
POST /api/v1/prospecting/start
Authorization: Bearer <jwt_token>

Body:
{
  "business_type": "Restaurants",
  "city": "Madrid, Spain"
}
```

### Prospects
```http
GET /api/v1/prospects
Authorization: Bearer <jwt_token>
```

```http
GET /api/v1/prospects/{id}
Authorization: Bearer <jwt_token>
```

```http
DELETE /api/v1/prospects/{id}
Authorization: Bearer <jwt_token>
```

### Enrichment
```http
POST /api/v1/prospects/{id}/generate-prompt
Authorization: Bearer <jwt_token>
```

### HTML Demo
```http
POST /api/v1/prospects/{id}/upload-html
Authorization: Bearer <jwt_token>
Content-Type: multipart/form-data

Form:
- demo_html: <.html file>
```

### Outreach
```http
POST /api/v1/prospects/{id}/send-email
Authorization: Bearer <jwt_token>
```

## 📊 Prospect Statuses

The system manages each prospect’s lifecycle through statuses:

| Status | Description | Available Actions |
|--------|-------------|-------------------|
| `new` | Newly found, unprocessed | Generate Prompt |
| `enriching` | AI analyzing business data | — (in progress) |
| `prompt_generated` | Demo prompt ready | Upload HTML |
| `demo_uploaded` | Demo deployed and accessible | Send Email |
| `contacted` | Presentation email sent | View history |
| `error` | Error in process (see message) | Retry |

## 🔐 Security and Privacy

- **Row Level Security (RLS):** Each user only sees their own prospects in PostgreSQL
- **JWT Tokens:** Secure authentication with Supabase Auth
- **Input Validation:** Pydantic v2 validates all API data
- **Configured CORS:** Only allowed origins can access the backend
- **Secure Secrets:** Sensitive environment variables are never exposed in code

## 🛠️ Development

### Backend Structure

The backend follows a **modular and scalable** architecture:

```text
app/
├── api/              # Routers and endpoints
├── core/             # Main services
├── models/           # Pydantic models
├── config.py         # Centralized configuration
└── dependencies.py   # Dependency injection (DI)
```

**Main services:**

- **ProspectingService:** Integration with Google Maps Places API
- **EnrichmentService:** AI data analysis (Claude via GitHub Models)
- **ImageAnalyzer:** Visual analysis of business photos
- **OutreachService:** AI email writing and sending
- **WebScraperAdvanced:** Extraction of additional website data

### Frontend Structure

The frontend uses **Next.js App Router** with a modern structure:

```text
src/
├── app/              # Next.js App Router
│   ├── page.tsx      # Home
│   ├── layout.tsx    # Global layout
│   ├── dashboard/    # Dashboard
│   ├── login/        # Authentication
│   └── prospects/    # Prospect details
├── lib/              # Utilities and clients
│   ├── api-client.ts # HTTP client (axios-like)
│   └── supabase/     # Supabase client
└── types/            # TypeScript types
```

**Main components:**

- **ProspectingForm:** Search for new businesses
- **ProspectsTable:** Interactive prospects table
- **ProspectDetailView:** Detailed prospect view
- **DashboardClient:** Main interactive dashboard

## 🐛 Troubleshooting

### Frontend cannot connect to backend

```text
Error: Failed to fetch from /api/...
```

**Solution:**
- Verify backend is running at `http://localhost:8000`
- Check `NEXT_PUBLIC_API_URL` in `.env.local` points to the correct URL
- Ensure CORS is configured correctly in `backend/app/config.py`

### "Missing required environment variables"

```text
RuntimeError: Missing required environment variables: GOOGLE_MAPS_API_KEY, ...
```

**Solution:**
- Verify all variables in backend `.env` are present and have no extra spaces
- Make sure keys do not contain extra quotes
- Restart backend after changing `.env`

### Google Maps returns 0 results

**Checks:**
- Did you enable **Places API (New)** in Google Cloud Console?
- Does your API key allow Places API (New)?
- Did you type the city correctly? (e.g., "Madrid, Spain")
- Does that business type exist in that area?

### Emails are not being sent

**Checks:**
- Did you create a Resend API key?
- Did you verify a domain in Resend?
- Does `FROM_EMAIL` match a verified domain?
- Is your GitHub Models token valid?

### Supabase "unauthorized" error

**Solution:**
- Sign in first on the login page
- Verify JWT token is stored correctly
- Clear cookies and localStorage if you changed Supabase keys

## 🚀 Deployment

### Deploying Frontend (Vercel)

```bash
# Connect your repository to Vercel
# Add environment variables in Vercel:
# - NEXT_PUBLIC_SUPABASE_URL
# - NEXT_PUBLIC_SUPABASE_ANON_KEY
# - NEXT_PUBLIC_API_URL (backend URL)

# Vercel automatically deploys on each push
```

### Deploying Backend (Railway/Render)

```bash
# Option 1: Railway (recommended)
# - Connect your repo on railway.app
# - Add environment variables
# - Automatic deploy

# Option 2: Render
# - Deploy via render.com
# - Specify command: uvicorn main:app --host 0.0.0.0 --port $PORT
```

### Database (Supabase)

Supabase manages the database automatically. You only need to:
- Ensure the `supabase/schema.sql` schema is executed
- Configure Storage permissions for the `demos` bucket

## 📚 Useful Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Next.js Documentation](https://nextjs.org/docs)
- [Supabase Documentation](https://supabase.com/docs)
- [Google Maps Places API](https://developers.google.com/maps/documentation/places/web-service)
- [GitHub Models](https://github.blog/ai-and-ml/github-models/)
- [Resend Email API](https://resend.com/docs)

## 📈 Future Roadmap

- [ ] Multi-language support
- [ ] Analytics and metrics dashboard (conversion rates, etc.)
- [ ] CRM integrations (Salesforce, HubSpot)
- [ ] Webhooks for external automations
- [ ] Video support in demos
- [ ] A/B testing for different email versions
- [ ] Template system for different industries
- [ ] Additional SMS integration (Twilio)
- [ ] Desktop app with Electron
- [ ] Public API for third parties

## 💡 Notable Technical Highlights

### 🔄 Async/Await in Backend
The backend uses **asynchronous programming** with FastAPI to handle multiple requests concurrently without blocking.

### 🎯 Validation with Pydantic v2
All data is automatically validated against Pydantic schemas with clear error messages.

### 🗄️ PostgreSQL with Row Level Security
Each user has isolated access to their data directly in the DB, without app-level access logic.

### 🤖 Using LLMs with no additional cost
Integration with **GitHub Models** (free for GitHub users) using Claude GPT-4o.

### 🖼️ Image Analysis
Business photo processing with Pillow for automatic visual analysis.

### ⚡ Modern Frontend
Next.js 14 with App Router, TypeScript, Tailwind CSS, and SSR for better UX and SEO.

## 📝 License

This project is licensed under the **MIT License**. You are free to use, modify, and distribute it.

## 👤 Author

**Mateo** — Full Stack Developer

- GitHub: [@mateo-your-username](https://github.com)
- LinkedIn: [Mateo](https://linkedin.com)
- Email: contacto@mateo.dev

## 🤝 Contributions

Contributions are welcome! If you found a bug or have an idea:

1. **Fork** the repository
2. **Create a branch** for your feature (`git checkout -b feature/AmazingFeature`)
3. **Commit** your changes (`git commit -m 'Add some AmazingFeature'`)
4. **Push** to the branch (`git push origin feature/AmazingFeature`)
5. **Open a Pull Request**

## ⭐ If this was useful...

If this project helped you, consider giving it a ⭐ on GitHub. It means a lot!

---

<div align="center">

**Built with ❤️ to automate your sales pipeline**

[⬆ Back to top](#-prospector-web-ai)

</div>
