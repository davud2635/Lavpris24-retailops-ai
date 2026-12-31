import logging
import time

from dotenv import load_dotenv

load_dotenv()


from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from app.agent import ops_agent
from app.database import init_db
from app.guardrails import sanitize_input


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("lavpris24-retailops-ai")

app = FastAPI(title="Lavpris24 RetailOps AI – Supply Chain & Category Assistant")

@app.on_event("startup")
def startup():
    init_db()

class AskRequest(BaseModel):
    question: str

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/ask")
async def ask(req: AskRequest):
    start = time.perf_counter()
    clean_q, had_pii = sanitize_input(req.question)

    result = await ops_agent.run(clean_q)
    latency_ms = round((time.perf_counter() - start) * 1000, 1)

    logger.info(f"query_handled latency_ms={latency_ms} pii_masked={had_pii} sources={result.output.sources_used}")
    return {
        "answer": result.output.answer,
        "sources_used": result.output.sources_used,
        "recommended_action": result.output.recommended_action,
        "pii_masked": had_pii,
        "latency_ms": latency_ms,
    }

@app.get("/", response_class=HTMLResponse)
def ui():
    return """
    <html>
      <head><title>Lavpris24 RetailOps AI</title></head>
      <body style="font-family: sans-serif; max-width: 720px; margin: 40px auto; padding: 0 20px;">
        <h2>Lavpris24 RetailOps AI – Supply Chain & Kategori-Assistent</h2>
        <p>Stil et spørgsmål på tværs af ERP-lagerdata (SQL) og interne SOP'er (RAG).</p>
        <input id="q" style="width: 75%; padding: 10px;" placeholder="Fx: Hvilke varer har over 5% spild, og hvad siger vores SOP?" />
        <button onclick="send()" style="padding: 10px 16px;">Spørg</button>
        <pre id="out" style="background: #f4f4f4; padding: 16px; margin-top: 20px; white-space: pre-wrap;"></pre>
        <script>
          async function send() {
            document.getElementById('out').innerText = 'Tænker...';
            const res = await fetch('/ask', {
              method: 'POST',
              headers: {'Content-Type': 'application/json'},
              body: JSON.stringify({question: document.getElementById('q').value})
            });
            document.getElementById('out').innerText = JSON.stringify(await res.json(), null, 2);
          }
        </script>
      </body>
    </html>
    """