# CareerLens AI — Career Intelligence Platform

> **Smart India Hackathon (SIH) Project**  
> Developed for KMCLU | Built with **Streamlit**, **Google Gemini AI**, **PyMuPDF**, and **Apify**.

---

## 🌟 Overview

CareerLens AI is a Streamlit prototype for resume structure analysis, job matching, interview practice, cover-letter drafting, and skill-gap planning. Gemini features use Google's GenAI SDK when an API key is configured. Without a key, the app uses local structural checks and clearly labels benchmark job data; it does not fabricate AI scores or candidate achievements.

---

## 🚀 Key Features

1. **📄 Intelligent ATS Resume Analyzer**:
   - Extract raw text and structure from PDF resumes using `PyMuPDF`.
   - A transparent heuristic estimate (0–100) based on extracted text, contact details, common sections, detected skills, action verbs, metrics, and length. It is not a prediction of an employer's ATS result.
   - Action verb and quantifiable metric detectors.
   - Instant "Sample Resume" loader for zero-friction demonstration.
   - Tailored job-specific alignment scoring against any user-supplied Job Description.

2. **💼 Smart Job Search & Recommendation Engine**:
   - `JobSearchService` supports an optional Apify source and a curated benchmark dataset for offline exploration.
   - Match percentages are skill-overlap estimates; listings from the benchmark dataset are labeled as such.
   - Filter by Role, Location, Experience Level (Entry, Mid, Senior), and Remote status.
   - 1-click "Tailor Resume" to align candidate bullets with any job card.

3. **🎙️ AI Career Coach & Interview Simulator**:
   - Gemini generates role-aware interview questions and answer feedback when configured. Offline mode does not assign invented answer scores.
   - The cover-letter builder generates with Gemini or offers an editable, neutral offline template. Download as `.txt`.

4. **🔌 Model Context Protocol (MCP) Server**:
   - Ready-to-use stdio JSON-RPC MCP server (`mcp_server.py`) exposing `search_jobs` and `parse_resume_pdf` to AI agents (Antigravity, Cursor, Claude Desktop).

---

## 🛠️ Project Structure

```bash
SIH/
├── app.py              # Main Streamlit web application & UI
├── mcp_server.py       # Model Context Protocol stdio server for AI tools
├── requirements.txt    # Project Python dependencies
├── pyproject.toml      # Modern package metadata (uv compatible)
├── uv.lock             # uv dependency lockfile
├── .env                # Local API keys (Gemini, Apify)
├── src/
│   ├── __init__.py
│   └── job_api.py      # JobSearchService engine & benchmark datasets
└── README.md           # Documentation & instructions
```

---

## 💻 How to Run on Localhost

### 1. Prerequisites
Ensure you have Python 3.11+ installed. Python 3.13 is selected for local development.

### 2. Configure Environment Variables
Open the `.env` file in the project root:
```ini
# Google Gemini API Key (Get a free key at https://aistudio.google.com/)
GEMINI_API_KEY=your_gemini_api_key_here

# Optional: Apify token for live scraping
APIFY_API_TOKEN=your_apify_token_here
```
The sample resume is synthetic and only loads when you choose **Load Sample Resume**. Without a Gemini key, resume structure analysis, benchmark job search, and the generic roadmap template remain available; Gemini-generated interview feedback and semantic reviews require a key.

### 3. Launch the Web Application
Install the locked project dependencies first so the Streamlit process can import PyMuPDF for PDF reading:

```bash
# Recommended: creates/updates the project environment from uv.lock
uv sync --locked
uv run streamlit run app.py
```

Or install into and launch from the same Python virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Streamlit will launch locally at:
👉 **`http://localhost:8501`**

### 4. Running with Docker (Optional)
You can also build and containerize the application:
```bash
docker build -t careerlens-ai .
docker run -p 8501:8501 --env-file .env careerlens-ai
```

---

## 🧪 Running the MCP Server
To run the MCP server for external AI agents:
```bash
uv run python mcp_server.py
```
Supported MCP tools:
- `search_jobs`: Query jobs with role, location, experience, remote status, and candidate skills.
- `parse_resume_pdf`: Extract text and structural metrics from a local PDF resume.
