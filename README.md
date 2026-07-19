# 🌟 Smart DevTool for API Integration - Kid-Friendly Complete Guide 🌟

Welcome! If you've ever wanted to know how different computer apps talk to each other, how robots (AI) can read web pages, or how to write a full web application from scratch, you are in the correct place!

This guide is written in simple, fun terms. Even if you've never coded a project like this before, you'll understand exactly how it works and how we built it.

---

## 🗺️ Table of Contents
1. **What Does This Project Do?** (The Vending Machine and the Waiter)
2. **The Core Building Blocks** (Frontend, Backend, Database, and AI)
3. **Project Directory Map** (A Tour of the Folders)
4. **Step-by-Step Code Guide** (How to write this project yourself)
5. **How to Run it Locally** (Step-by-step setup)
6. **Understanding Sandbox Mode** (How it works without an API key)

---

## 1. 🍭 What Does This Project Do?

Imagine you want to buy a candy bar from a **vending machine**.
*   The vending machine has different buttons (like `A1` for chocolate, `B2` for sour gummies).
*   In the computer world, these buttons are called **API Endpoints**. An **API (Application Programming Interface)** is just a vending machine of data.
*   To get a snack, you have to press the button and pay some money. In programming, this is sending a request and passing a password (called **Authentication**).

Our **Smart DevTool** is a robot helper. You give it the website link (URL) of any vending machine (API documentation), and tell it what snack you want to make (your **Use Case**, e.g., *"I want to create a customer account and bill them"*).

The tool will:
1.  Go read the vending machine manual (Scrape/Crawl the documentation).
2.  Find out what buttons exist (Extract Endpoints like `/v1/customers`).
3.  Figure out what password format it needs (Extract Authentication).
4.  Pick the best buttons for your specific snack order (Rank by Relevance).
5.  Generate a **Remote Control** (a client wrapper class) in Python, Go, TypeScript, Java, or JavaScript so you can just press a button in your code (like `client.create_customer()`) instead of manually rewiring the vending machine!

---

## 2. 🧱 The Core Building Blocks

A modern web application has three main parts, plus our AI brain:

```
  ┌──────────────────────────────────────────────────────────┐
  │                   1. THE FRONTEND (React)                 │
  │     This is the dashboard screen you click and see.      │
  └────────────────────────────┬─────────────────────────────┘
                               │ (Talks via HTTP Requests)
                               ▼
  ┌──────────────────────────────────────────────────────────┐
  │                   2. THE BACKEND (FastAPI)               │
  │   This is the waiter that coordinates all operations.    │
  └─────────────┬──────────────────────────────┬─────────────┘
                │                              │
                ▼                              ▼
  ┌──────────────────────────┐   ┌───────────────────────────┐
  │  3. THE DATABASE (SQL)   │   │   4. THE AI LAYER (LLM)   │
  │ Stores history & logs.   │   │ Gemini reads and thinks.  │
  └──────────────────────────┘   └───────────────────────────┘
```

*   **1. The Frontend (React + TypeScript + Tailwind)**: This is the user interface. It has text inputs, buttons, and loading spinner animations. We use Tailwind CSS to make it look dark, glowing, and futuristic (glassmorphic panel style).
*   **2. The Backend (FastAPI)**: This is the controller. It receives commands from the frontend, crawls web pages, queries the database, and talks to the AI.
*   **3. The Database (SQLite/PostgreSQL + SQLAlchemy)**: This is the memory. It remembers previous API documentation crawls and code wrapper files so you can revisit them in the **History** tab.
*   **4. The AI Layer (Gemini/OpenAI)**: This is the brain. It reads the raw crawled webpage text, structures it into JSON format, and writes the client wrapper code.

---

## 3. 📂 Project Directory Map

Here is how all the folders and files are organized. It uses the **Repository Pattern** (decoupling SQL queries) and **Service Layer Pattern** (grouping business logic):

```
smart_dev/
├── backend/                  # 🐍 Backend (Python)
│   ├── app/
│   │   ├── config.py         # Application settings & environment keys
│   │   ├── main.py           # The starting entrypoint & router registry
│   │   ├── database/         # Database connection helpers
│   │   │   ├── base_class.py # Core base for SQL models
│   │   │   └── session.py    # Database connection creator
│   │   ├── models/           # Database tables layout
│   │   │   └── database.py   # Tables for API Docs, Endpoints, and Wrappers
│   │   ├── repositories/     # Database query functions (SQL CRUD operations)
│   │   │   ├── base.py       # Generic CRUD base
│   │   │   └── api_doc.py    # Specfic queries for doc records
│   │   ├── schemas/          # Pydantic schemas (validates request/response data)
│   │   ├── prompts/          # AI prompt templates
│   │   ├── crawlers/         # Scraper scripts
│   │   │   └── crawler.py    # Recursive document downloader
│   │   └── services/         # Business logic services
│   │       ├── llm.py        # Brain interface (Gemini/OpenAI calls & Sandbox fallback)
│   │       ├── doc_fetcher.py# Coordinates scraping and caching
│   │       ├── doc_analyzer.py# AI analyzer for auth & endpoints
│   │       └── wrapper_generator.py # Emits wrapper code in Python/Go/TS/Java
│   └── tests/                # 🧪 Pytest testing files
└── frontend/                 # ⚛️ Frontend (React + TS + Tailwind)
    ├── src/
    │   ├── components/       # Reusable layout and card structures
    │   ├── pages/            # App screens (Dashboard, Results, CodeGen, History)
    │   ├── services/         # Axios API connection to backend
    │   ├── App.tsx           # State manager & views switcher
    │   └── index.css         # Styling, mesh gradient background
    └── package.json          # Node dependencies
```

---

## 4. 🛠️ Step-by-Step Code Guide: How to build it!

If you wanted to program this project yourself from a blank folder, here is the order you would write the code:

### Step 4.1: Configure Settings & Database tables
First, define your environment variables (in `app/config.py`) using Pydantic Settings so your app knows your API keys and database path.
Then, create your database structure (in `app/models/database.py`). Using SQLAlchemy, we map tables to Python classes:
*   `APIDocumentation`: Stores the parsed webpage URL, Title, and text.
*   `Endpoint`: Stores the HTTP method (GET, POST), path (like `/v1/users`), and request/response JSON schemas.
*   `GeneratedWrapper`: Stores generated code (like Python/Go clients) linked to the API.

### Step 4.2: Build the Repository Layer
Instead of writing SQL statements like `SELECT * FROM endpoints` directly inside your API routes, create a repository class (in `app/repositories/`).
1.  **Base Repository**: A generic class with basic functions like `get(id)`, `create(data)`, and `delete(id)`.
2.  **Subclasses**: Specialized queries (e.g. `api_doc_repo.get_by_url()` to check if we already crawled a page in the past).
*   *Why we do this*: It keeps our code clean, reusable, and allows changing the database from SQLite to PostgreSQL without rewriting the backend routes.

### Step 4.3: Write the Scraper (Crawler)
Create a web scraper (in `app/crawlers/crawler.py`):
1.  Send an HTTP request to download the raw HTML of the documentation URL.
2.  Use **BeautifulSoup4** to extract links within the same website.
3.  Use **Trafilatura** to extract the clean, readable text from the HTML, discarding headers, footers, and advertisement text.
4.  Limit the crawler to at most 3 pages to make it super fast!

### Step 4.4: Program the AI Layer (The Brain)
Configure the AI client wrapper (in `app/services/llm.py`):
1.  Create an asynchronous function that sends prompts to Gemini using Google's OpenAI compatibility base URL (`https://generativelanguage.googleapis.com/v1beta/openai/`).
2.  **Structured JSON Mode**: Force the AI to return output matching our exact JSON schemas.
3.  **Automatic Sandbox Fallback**: *Crucial step!* Wrap the API call in a `try/except` block. If a `429 Rate Limit` or quota error occurs, catch it and call local functions (`handle_sandbox_json` / `handle_sandbox_text`) to return realistic payments API endpoints and client code templates.

### Step 4.5: Create the Services
Services group our business actions (in `app/services/`):
*   `doc_analyzer.py`: Formats the crawled text, sends it to the LLM, parses the JSON response, and saves the extracted endpoints/SDKs to the database.
*   `wrapper_generator.py`: Takes the chosen endpoints, formatting details, and target language, and asks the LLM to write a client class.

### Step 4.6: Code the FastAPI Routes
Create backend endpoints (in `app/api/endpoints/`):
*   `POST /analyze`: Coordinates scraping, endpoint extraction, usecase matching, and SDK suggestion.
*   `POST /generate-wrapper`: Generates the wrapper client class.
*   `GET /history`: Retrieves previously analyzed APIs.

### Step 4.7: Build the React Dashboard
On the frontend:
1.  Set up the API connection wrapper (in `src/services/api.ts`) using Axios.
2.  Design the Layout (in `components/Layout.tsx`): A glassmorphic dark-theme sidebar navigation.
3.  Create the screens:
    *   `Dashboard.tsx`: Input URL and usecase, select language.
    *   `Results.tsx`: Displays endpoint cards (with expand buttons to show request/response JSON) and strategy recommendations.
    *   `CodeGen.tsx`: Shows generated code block with copy/download options.
    *   `History.tsx`: Card grid displaying previous crawls.

---

## 5. 🚀 How to Run the Project Locally

Follow these steps to run the servers on your computer:

### 1. Prerequisites
Make sure you have **Python 3.12+** and **Node.js 20+** installed on your system.

### 2. Configure Environment Variables
Copy `.env.example` to `.env` in both the root directory and the `backend/` directory:
```bash
cp .env.example .env
cp .env.example backend/.env
```
Open `.env` in a text editor and paste your Google AI Studio Gemini API Key:
```env
OPENAI_API_KEY=your_gemini_api_key_here
OPENAI_MODEL_NAME=gemini-3.5-flash
OPENAI_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
SQLALCHEMY_DATABASE_URI=sqlite+aiosqlite:///./smart_dev.db
```

### 3. Run the Backend Server
Open your terminal and navigate to the backend folder:
```bash
cd backend
python3 -m venv venv
source venv/bin/activate    # On Windows use: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --port 8000
```
*Your backend will boot up, automatically create the SQLite database file, and run on port 8000.*

### 4. Run the Frontend App
Open a *new* terminal window and navigate to the frontend folder:
```bash
cd frontend
npm install
npm run dev
```
*Your frontend Vite server will compile and start running on port 3000.*

Open [http://localhost:3000](http://localhost:3000) in your browser!

---

## 6. 🛡️ How Sandbox Mode Works (Offline Fallback)

If you don't have an API key or if you exceed Gemini's daily free tier quota (limit 20 requests per day), the backend will automatically fallback to **Sandbox Mode**:

1.  **Crawling**: You can type any URL (e.g. `https://example.com/docs`).
2.  **API Call Intercepted**: The backend catches the rate limit error.
3.  **Simulated Response**: Instead of failing, the backend supplies a beautiful mock payments API payload containing 3 endpoints (`/v1/customers`, `/v1/charges`, `/v1/refunds`), mock schemas, and installation SDK recommendations.
4.  **Wrapper Emitter**: When you click "Generate Client Wrapper", the backend uses pre-written local code templates to generate Python, JavaScript, TypeScript, Go, or Java wrapper client code.

This guarantees you can test and demonstrate the full user experience of your application completely for free!


https://developer.spotify.com/documentation/web-api/
Fetch the user's top 10 played tracks