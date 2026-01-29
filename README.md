# 🔬 PubMed Systematic Review Extractor

A microservices-based application designed to automate the retrieval of **Systematic Reviews** from PubMed. The system identifies Open Access papers, retrieves their full content in XML format, and extracts structured sections (Introduction, Methods, Results, Discussion) for downstream analysis (e.g., by LLMs).

## 🏗 Architecture

The project consists of three independent services communicating via HTTP:

1.  **Frontend (Streamlit, port 8501):** User Interface. Allows users to input a search category and view results interactively.
2.  **Backend (FastAPI, port 8000):** Business Logic. Searches for article IDs in PubMed and orchestrates the data retrieval process.
3.  **Scraper (FastAPI + BS4, port 8001):** Specialized Worker. Fetches XML for a specific article and parses it to extract text sections.

---

## 🚀 Quick Start (Docker Compose) - Recommended

This is the easiest way to run the application. Requires [Docker Desktop](https://www.docker.com/products/docker-desktop/).

1.  **Clone or download the repository.**
2.  **Open a terminal in the project folder.**
3.  **Run the containers:**
    ```bash
    docker-compose up --build
    ```
4.  **Access the application:**
    Open your browser and go to: [http://localhost:8501](http://localhost:8501)

To stop the application, press `Ctrl+C` in the terminal or run `docker-compose down`.

---

## 🛠 Manual Setup (Without Docker)

If you prefer to run the application locally in a Python environment:

### 1. Prerequisites
Ensure you have Python 3.8+ installed. Install the required dependencies:

```bash
pip install fastapi uvicorn requests beautifulsoup4 lxml streamlit

```

### 2. Running the Services

You need to open **3 separate terminals** and run one service in each:

**Terminal 1 (Scraper Service):**

```bash
python scraper_service.py
# Runs on: http://localhost:8001

```

**Terminal 2 (Backend Service):**

```bash
python backend_service.py
# Runs on: http://localhost:8000

```

**Terminal 3 (Frontend App):**

```bash
streamlit run frontend_app.py
# Runs on: http://localhost:8501

```

---

## 📂 Project Structure

```text
.
├── backend_service.py    # Core logic and PubMed API communication
├── scraper_service.py    # XML parsing and section extraction logic
├── frontend_app.py       # User Interface (Streamlit)
├── docker-compose.yaml   # Container orchestration config
├── Dockerfile            # Environment definition for all services
└── README.md             # Project documentation

```

## ⚙️ Tech Stack

* **Python 3.10+**
* **FastAPI** (REST API)
* **BeautifulSoup4 & lxml** (Scraping/Parsing XML)
* **Streamlit** (UI)
* **Docker & Docker Compose** (Containerization)
* **PubMed Entrez Utilities API** (Data Source)

## 📝 Notes

* The application filters specifically for **Systematic Reviews** that are available as **Free Full Text (Open Access)**.
* If running locally without Docker, ensure ports 8000, 8001, and 8501 are not in use by other applications.
* The services automatically detect if they are running in Docker or locally to adjust the API URLs.
