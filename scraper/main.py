import uvicorn


def main():
    uvicorn.run("scraper_service:app", host="0.0.0.0", port=8001, reload=True)

if __name__ == "__main__":
    main()