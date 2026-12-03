# AI Marketing Intelligence Assistant

An AI-powered web application that analyzes a website's SEO health, compares two websites, and provides actionable recommendations.

> **Project status:** Documentation draft. Verify the setup commands, dependency versions, and final screenshots against the current repository before submission.

## Features

- **Website SEO audit:** Fetches a website and extracts its title, meta description, H1 headings, links, and images.
- **SEO scoring:** Calculates an SEO score out of 100 using title, meta description, H1, image alt text, and internal-link checks.
- **Link analysis:** Separates internal and external links and checks internal links for HTTP errors.
- **Competitor comparison:** Compares two websites using SEO-related metrics and identifies the stronger result.
- **AI recommendations:** Uses Google's Gemini model to generate practical SEO recommendations and competitor insights.
- **PDF report:** Generates a downloadable PDF report for an SEO audit.

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite |
| Backend | Python, FastAPI |
| AI | Google Gemini API (`google-genai`) |
| Web crawling / parsing | Requests, Beautiful Soup |
| Data validation | Pydantic |
| Charts | Chart.js / react-chartjs-2 |
| PDF generation | ReportLab |

Confirm the exact package names and versions in the project's dependency files.

## Project Structure

The structure below reflects the modules used during development. Adjust it if the repository has a different layout.

```text
ai-marketing-intelligence-assistant/
├── app/
│   ├── ai/
│   │   └── recommendations.py
│   ├── api/
│   │   └── routes.py
│   ├── crawler/
│   │   └── website_crawler.py
│   ├── reports/
│   │   └── pdf_report.py
│   └── seo/
│       └── scoring.py
├── frontend/
│   └── src/
│       ├── App.jsx
│       └── App.css
├── tests/
├── main.py
├── .env.example
├── .gitignore
└── README.md
```

## Prerequisites

- Python installed
- Node.js and npm installed
- A Google Gemini API key
- Git (if cloning the repository)

## Setup and Run

### 1. Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd ai-marketing-intelligence-assistant
```

### 2. Set up the backend

On Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If the project does not contain `requirements.txt`, install the dependencies listed in the backend's dependency file instead. Do not create a dependency file by guessing package versions.

### 3. Configure the Gemini API key

Create a `.env` file in the backend/project root location expected by the application:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Keep `.env` private. Never commit API keys or other secrets to Git.

### 4. Start the backend

Run this from the directory containing `main.py`:

```powershell
uvicorn main:app --reload
```

Backend: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs

### 5. Set up and start the frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Frontend: http://localhost:5173

## How to Use

1. Open the frontend in your browser.
2. Enter a website URL and run the SEO audit.
3. Review the SEO score, audit metrics, links, headings, and images.
4. Read the AI-generated recommendations.
5. Download the PDF audit report.
6. Enter two website URLs in the competitor comparison section.
7. Review the comparison metrics, winner, and AI-generated insights.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/audit` | Analyze a website and return SEO results |
| POST | `/api/compare` | Compare two websites |
| POST | `/api/audit/pdf` | Generate and download an audit PDF |

Check `/docs` for the exact request and response schemas in the running application.

## Testing

Run the project's tests from the backend/project root:

```powershell
pytest
```

The development work previously reported **20 passing tests**. Re-run the tests on the final commit and update this statement if the result changes.

## Security Notes

- Do not commit `.env`, API keys, virtual environments, or `node_modules`.
- The crawler validates HTTP/HTTPS URLs and checks redirect destinations.
- Review crawler behavior and deployment security before exposing the API publicly.
- Use the application only on websites you are authorized to analyze.

## Known Limitations / Items to Verify

- Some websites may block automated requests or return incomplete HTML.
- SEO checks are rule-based indicators and do not replace a full technical SEO assessment.
- Gemini-generated recommendations may be incomplete or inaccurate; review them before acting.
- Confirm the final dependency files, project tree, test count, and deployment instructions before submission.
