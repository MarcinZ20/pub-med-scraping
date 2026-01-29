import requests
from fastapi import FastAPI, HTTPException
from bs4 import BeautifulSoup
import uvicorn

app = FastAPI(title="Microservice: Scraper")

BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"

def get_pmc_id(pmid: str):
    """Changes PMID (PubMed ID) for PMCID (PubMed Central ID) required to access the full text"""
    url = f"{BASE_URL}/elink.fcgi?dbfrom=pubmed&db=pmc&id={pmid}&retmode=json"
    try:
        response = requests.get(url).json()
        pmc_id = response['linksets'][0]['linksetdbs'][0]['links'][0]
        return pmc_id
    except (KeyError, IndexError):
        return None

def parse_xml_sections(xml_data: str):
    """Parses XML and retrieves the sections."""
    soup = BeautifulSoup(xml_data, "xml")
    sections = {
        "introduction": "",
        "methods": "",
        "results": "",
        "discussion": "",
        "acknowledgements": ""
    }

    mapping = {
        "intro": "introduction",
        "method": "methods",
        "result": "results",
        "discuss": "discussion",
        "conclus": "discussion",
        "acknowledg": "acknowledgements"
    }

    for sec in soup.find_all("sec"):
        title_tag = sec.find("title")
        if title_tag:
            title_text = title_tag.get_text().lower()
            for key, target_field in mapping.items():
                if key in title_text:
                    paragraphs = [p.get_text().strip() for p in sec.find_all("p")]
                    if paragraphs:
                        sections[target_field] += "\n".join(paragraphs) + "\n"
    return sections

@app.get("/scrape/{pmid}")
async def scrape_paper(pmid: str):
    print(f"Scraper: Otrzymano żądanie dla PMID: {pmid}")

    pmc_id = get_pmc_id(pmid)
    if not pmc_id:
        raise HTTPException(status_code=404, detail="Brak dostępu Open Access (brak PMC ID)")

    fetch_url = f"{BASE_URL}/efetch.fcgi?db=pmc&id={pmc_id}&retmode=xml"
    response = requests.get(fetch_url)

    if response.status_code != 200:
        raise HTTPException(status_code=500, detail="Błąd pobierania XML z PubMed")

    data = parse_xml_sections(response.text)

    return {"pmid": pmid, "pmc_id": pmc_id, "sections": data}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)