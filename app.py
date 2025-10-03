import requests
from fastapi import FastAPI, Query
from config import BASE_URL, FAQ_ENDPOINT, AUTH_HEADERS

app = FastAPI(
    title="FNI FAQ API",
    description="Search FAQ questions and answers from the FNI knowledge base.",
    version="1.0.0"
)

def fetch_faqs():
    """Fetch FAQs from the authenticated API endpoint"""
    url = f"{BASE_URL}{FAQ_ENDPOINT}"
    response = requests.get(url, headers=AUTH_HEADERS)

    if response.status_code == 200:
        try:
            return response.json()
        except Exception:
            return None
    return None

def search_similar_answers(question, faq_data):
    """Return all FAQs where the keyword/substring appears in the question or answer"""
    results = []

    if not faq_data or "data" not in faq_data:
        return results

    query = question.lower().strip()
    faq_items = faq_data["data"].get("result", [])

    for item in faq_items:
        q = item.get("question") or item.get("title") or ""
        a = item.get("response") or item.get("answer") or item.get("content") or ""
        text = f"{q} {a}".lower()

        if query in text:  
            results.append({"question": q, "answer": a})

    return results

@app.get("/search")
def search_faq(question: str = Query(..., description="Your question or keyword")):
    """
    Search FAQs for matching answers.
    Example: /search?question=hard copy
    """
    faq_data = fetch_faqs()
    matches = search_similar_answers(question, faq_data)

    if matches:
        return {"success": True, "matches": matches}
    else:
        return {
            "success": False,
            "message": "No related FAQs found. Please try different keywords."
        }

@app.get("/")
def root():
    return {"message": "Welcome to FNI FAQ API. Use /search?question=your_query"}
