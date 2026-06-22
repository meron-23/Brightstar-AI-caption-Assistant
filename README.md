# Brightstar AI Caption Assistant

An internal brand agency tool designed for social media managers to generate high-quality, targeted social media captions for multiple clients. This prototype simulates a **multi-agent AI workflow** to ensure that all copy respects individual client profiles, voice consistency, audience alignment, and platform-specific formatting guidelines.

---

## Application Screenshots

### 1. Brand Profiles Directory
Displays the current client portfolio cards loaded dynamically from `data/clients.json`.
![Brand Profiles Directory](assets/clients_list.png)

### 2. Client Registration Panel
Expandable form allowing agency managers to quickly onboard new client brands, updating the local JSON storage in real time.
![Client Registration Panel](assets/add_client.png)

### 3. Caption Generation & Multi-Agent Scoring Dashboard
Provides input settings, runs the full agent pipeline sequentially, and displays the drafted copy, hashtag badges, and interactive Plotly scoring metrics.
![Caption Generation Dashboard](assets/generate_captions.png)

---

## Tech Stack

* **Frontend**: [Streamlit](https://streamlit.io/) (Clean, interactive dashboard layout)
* **Visual Data Presentation**: [Plotly](https://plotly.com/) (Horizontal bar charts for quality reviews)
* **LLM Engine**: [Gemini API](https://ai.google.dev/) via the modern official `google-genai` Python library
* **Configuration**: `python-dotenv` (Checks for environment variables)
* **Database**: Local structured JSON file (`data/clients.json`)
* **Architecture**: Modular Python classes separated into specialized AI agents

---

## System Architecture & Agent Workflow

The application operates as a sequential multi-agent orchestration pipeline. Below is the workflow diagram:

```mermaid
graph TD
    A[app.py: User Input & Settings] --> B[Agent 1: Brand Context Agent]
    B -- Loads data/clients.json & requests brand briefing --> C((Gemini API))
    C -- Returns brand briefing guideline --> B
    B --> D[Agent 2: Caption Generator Agent]
    D -- Accepts briefing, topic, promo & cta --> E((Gemini API))
    E -- Returns 3 raw caption options --> D
    
    subgraph Option loop [Loop for Options A, B, C]
        D --> F[Agent 3: Hashtag Generator Agent]
        F -- Requests optimized hashtags --> G((Gemini API))
        G -- Returns 8-12 hashtags --> F
        
        D --> H[Agent 4: Quality Review Agent]
        H -- Audits brand, audience, platform, cta --> I((Gemini API))
        I -- Returns 1-10 scores & feedback JSON --> H
    end
    
    F --> J[app.py: Renders Output UI]
    H --> J
    J --> K[Plotly Rating Charts]
```

---

## Project Structure

```
Brightstar AI Caption Assistant/
├── app.py                      # Main Streamlit Frontend & Orchestrator
├── requirements.txt            # Python Dependencies
├── .env.example                # Configuration blueprint
├── assets/                     # Application screenshots
│   ├── clients_list.png
│   ├── add_client.png
│   └── generate_captions.png
├── data/
│   └── clients.json            # Client database file
└── agents/
    ├── __init__.py
    ├── llm_client.py           # Unified Gemini client connector
    ├── brand_context_agent.py  # Agent 1: Retrieves client and synthesizes briefs
    ├── caption_generator_agent.py # Agent 2: Generates 3 caption drafts
    ├── hashtag_generator_agent.py # Agent 3: Platform-optimized hashtags
    └── quality_review_agent.py # Agent 4: Quality Auditor and grader
```

### Agent Directory Details
1. **Brand Context Agent (`brand_context_agent.py`)**
   * *Role*: Formulate an agency writing persona.
   * *Process*: Reads raw details from `clients.json` and instructs Gemini to generate a professional writing briefing for the brand.
2. **Caption Generator Agent (`caption_generator_agent.py`)**
   * *Role*: Write high-converting platform copy.
   * *Process*: Generates exactly three distinct caption options utilizing the brand guide, promotions, calls to action, and platform specifics.
3. **Hashtag Generator Agent (`hashtag_generator_agent.py`)**
   * *Role*: Handle post optimization and SEO.
   * *Process*: Reviews the caption option, platform constraints, and industry to provide 8-12 relevant hashtags.
4. **Quality Review Agent (`quality_review_agent.py`)**
   * *Role*: Audit caption quality control.
   * *Process*: Grades each caption on a 1-10 scale across Brand Voice Alignment, Audience Fit, Platform Optimization, and CTA Presence, detailing suggestions in a review report.

---

## Setup & Run Instructions

### 1. Clone & Enter Directory
Clone this repository to your local machine and open the project directory.

### 2. Set Up Virtual Environment (Recommended)
Create and activate a python virtual environment:
```powershell
python -m venv venv
# On Windows:
venv\Scripts\Activate.ps1
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 4. Configure API Credentials
Create a `.env` file in the root directory by copying the example file:
```powershell
copy .env.example .env
```
Open `.env` and fill in your Gemini API Key:
```env
GEMINI_API_KEY=your-actual-api-key-here
```
*Note: You can also launch the app directly and paste your key into the sidebar API configuration form.*

### 5. Launch the Streamlit App
```powershell
streamlit run app.py
```
The app will automatically open in your default browser at `http://localhost:8501`.
