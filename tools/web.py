import os
import requests
from dotenv import load_dotenv
import requests
from bs4 import BeautifulSoup

load_dotenv()
MAX_READ_CHARS = 12_000
SERPER_API_KEY = os.environ["SERPER_API_KEY"]

def web_search(query:str, num_results: int=5) -> dict:
    try:
        response=requests.post(
            "https://google.serper.dev/search",
            headers={
                "X-API-KEY": SERPER_API_KEY,
                "Content-Type": "application/json",
            },
            json={
                "q": query,
                "num": num_results,
            },
            timeout=30
        )
        data = response.json()
        results=[]
        for item in data.get("organic", []):
            results.append({
                "title":item.get("title"),
                "url":item.get("link"),
                "snippet":item.get("snippet"),
            })
        return {"results":results}
    except Exception as e:
        return {"error": str(e)}



def web_fetch(url:str)->dict:
    try:
        response=requests.get(
            url,
            headers={"User-Agent":"Mozilla/5.0"},
            timeout=15
        )
        soup=BeautifulSoup(response.text, "html.parser")
        text=soup.get_text(
            separator=" ",
            strip=True
        )
        return {"url":url, "content":text[:MAX_READ_CHARS]}

    except Exception as e:
        return {"error":str(e)}
    
