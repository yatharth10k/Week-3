import requests

def paper_search(query: str, limit:int=5)->dict:
    try:
        response = requests.get(
            "https://huggingface.co/api/papers/search",
            params={
                "q": query,
                "limit": limit,
            },
            timeout=20,
        )
        response.raise_for_status()
        data = response.json()
        papers=[]
        for item in data:
            paper = item.get("paper", {})
            papers.append({
                "title":paper.get("title"),
                "arxiv_id":paper.get("id"),
                "summary":paper.get("summary"),
            })
        return {"papers":papers}
    except Exception as e:
        return {"error":str(e)}



def read_paper(arxiv_id: str) -> dict:
    response = requests.get(
        f"https://huggingface.co/api/papers/{arxiv_id}",
        timeout=20
    )
    response.raise_for_status()
    data = response.json()
    return {
        "title": data.get("title"),
        "summary": data.get("summary"),
        "authors": [
            author.get("name")
            for author in data.get("authors", [])
        ]
    }
