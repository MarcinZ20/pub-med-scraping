import requests
from fastapi import FastAPI
import os

app = FastAPI(title="Microservice: Backend Orchestrator")

SCRAPER_SERVICE_URL = os.getenv("SCRAPER_SERVICE_URL", "http://127.0.0.1:8001")
PUBMED_SEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
PUBMED_SUMMARY_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"

@app.get("/search-reviews")
async def search_reviews(category: str, top_k: int = 10):
    print(f"Searching for articles in: {category}")

    query = f"{category}[context] AND systematic review[pt] AND free full text[sb]"

    search_params = {
        "db": "pubmed",
        "term": query,
        "retmax": "5",
        "sort": "date",
        "retmode": "json"
    }

    search_res = requests.get(PUBMED_SEARCH_URL, params=search_params).json()
    id_list = search_res.get("esearchresult", {}).get("idlist", [])

    if not id_list:
        return {"message": "Nie znaleziono artykułów.", "results": []}

    results = []

    for pmid in id_list:
        summary_res = requests.get(f"{PUBMED_SUMMARY_URL}?db=pubmed&id={pmid}&retmode=json").json()
        try:
            title = summary_res['result'][pmid]['title']
        except KeyError:
            title = "No title"

        paper_data = {
            "pmid": pmid,
            "title": title,
            "content": None,
            "status": "pending"
        }

        try:
            scraper_res = requests.get(f"{SCRAPER_SERVICE_URL}/scrape/{pmid}")

            if scraper_res.status_code == 200:
                paper_data["content"] = scraper_res.json()["sections"]
                paper_data["status"] = "success"
            else:
                paper_data["status"] = "no_access_or_error"
                paper_data["error_detail"] = scraper_res.json().get('detail')

        except Exception as e:
            paper_data["status"] = "connection_error"
            paper_data["error_detail"] = str(e)

        results.append(paper_data)

    return {"category": category, "count": len(results), "papers": results}