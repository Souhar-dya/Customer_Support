import json
import logging
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from rank_bm25 import BM25Okapi
from dotenv import load_dotenv
from sarvamai import SarvamAI

load_dotenv()

app = FastAPI()

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Set up logging
logging.basicConfig(
    filename='app.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Load dataset and initialize BM25
with open('policies.json', 'r') as f:
    policies = json.load(f)

# Simple tokenization for BM25
tokenized_corpus = [doc['content'].lower().split() for doc in policies]
bm25 = BM25Okapi(tokenized_corpus)

# Models
class QueryRequest(BaseModel):
    query: str
    mode: str = "Strict" # "Strict" or "Friendly"

class SupportResponse(BaseModel):
    response: str
    retrieved_docs: list

SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")
sarvam_client = SarvamAI(api_subscription_key=SARVAM_API_KEY)

def call_sarvam_api(prompt: str, temperature: float, max_tokens: int) -> str:
    try:
        response = sarvam_client.chat.completions(
            model="sarvam-105b",
            messages=[{"role": "user", "content": prompt}],
            temperature=temperature,
            top_p=1,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content
    except Exception as e:
        error_msg = f"Sarvam API Error: {str(e)}"
        logging.error(error_msg)
        return error_msg

@app.post("/api/support")
def generate_response(req: QueryRequest):
    # Process query
    tokenized_query = req.query.lower().split()
    doc_scores = bm25.get_scores(tokenized_query)
    
    # Fallback Mode: Check if top score is too low (heuristic threshold)
    max_score = max(doc_scores) if doc_scores.any() else 0
    FALLBACK_THRESHOLD = 0.5
    
    top_n = bm25.get_top_n(tokenized_query, policies, n=3)
    
    if max_score < FALLBACK_THRESHOLD:
        fallback_msg = "Please escalate this issue to a human support agent."
        logging.info(f"Query: {req.query} | Mode: Fallback | Score: {max_score}")
        return {"response": fallback_msg, "retrieved_docs": []}

    # Construct context string
    context_str = "\n".join([f"- {doc['title']}: {doc['content']}" for doc in top_n])

    # Prompt Engineering based on Mode
    if req.mode == "Strict":
        temperature = 0.2
        max_tokens = 2000
        prompt = f"""You are a professional customer support assistant.
Use ONLY the provided policy context.
Do not add extra assumptions.
Context:
{context_str}
Customer Issue:
{req.query}
Give a clear and concise response."""
    else: # Friendly Mode
        temperature = 0.7
        max_tokens = 2000
        prompt = f"""You are a polite and empathetic support agent.
Use the policy context but respond in a friendly tone.
Context:
{context_str}
Customer Issue:
{req.query}"""

    # Call LLM
    ai_response = call_sarvam_api(prompt, temperature, max_tokens)
    
    # Use fallback message if AI response is missing due to token truncation
    final_text = str(ai_response) if ai_response else "I'm sorry, I could not generate a complete response. Please try again or rephrase your query."

    # Log interaction
    log_data = {
        "query": req.query,
        "mode": req.mode,
        "retrieved_docs": [doc['title'] for doc in top_n],
        "prompt": prompt,
        "params": {"temperature": temperature, "max_tokens": max_tokens}
    }
    logging.info(f"Interaction: {json.dumps(log_data)}")

    return {"response": final_text, "retrieved_docs": top_n}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
