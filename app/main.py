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
    <!DOCTYPE html>
    <html lang="da">
    <head>
      <meta charset="UTF-8" />
      <meta name="viewport" content="width=device-width, initial-scale=1.0" />
      <title>Lavpris24 RetailOps AI</title>
      <style>
        :root {
          --bg: #f8fafc;
          --card: #ffffff;
          --text: #0f172a;
          --muted: #64748b;
          --primary: #2563eb;
          --primary-hover: #1d4ed8;
          --border: #e2e8f0;
          --green-bg: #ecfdf5;
          --green-text: #065f46;
          --amber-bg: #fffbeb;
          --amber-text: #92400e;
        }
        * { box-sizing: border-box; }
        body {
          font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
          background: var(--bg);
          color: var(--text);
          margin: 0;
          padding: 40px 20px;
          line-height: 1.5;
        }
        .container { max-width: 780px; margin: 0 auto; }
        .header { margin-bottom: 24px; }
        .badge-top {
          display: inline-block;
          background: #dbeafe;
          color: #1e40af;
          font-size: 12px;
          font-weight: 600;
          padding: 4px 10px;
          border-radius: 999px;
          margin-bottom: 8px;
        }
        h1 { margin: 0 0 6px; font-size: 26px; }
        .subtitle { margin: 0; color: var(--muted); font-size: 15px; }

        .card {
          background: var(--card);
          border: 1px solid var(--border);
          border-radius: 12px;
          padding: 20px;
          box-shadow: 0 1px 3px rgba(0,0,0,0.05);
          margin-bottom: 20px;
        }
        .input-row { display: flex; gap: 10px; }
        input {
          flex: 1;
          padding: 12px 14px;
          border: 1px solid var(--border);
          border-radius: 8px;
          font-size: 15px;
          outline: none;
        }
        input:focus { border-color: var(--primary); }
        button.primary {
          background: var(--primary);
          color: white;
          border: none;
          border-radius: 8px;
          padding: 0 22px;
          font-size: 15px;
          font-weight: 600;
          cursor: pointer;
        }
        button.primary:hover { background: var(--primary-hover); }
        button.primary:disabled { opacity: 0.6; cursor: not-allowed; }

        .examples {
          display: flex;
          flex-wrap: wrap;
          gap: 8px;
          margin-top: 12px;
        }
        .chip {
          background: #f1f5f9;
          border: 1px solid var(--border);
          color: #334155;
          font-size: 13px;
          padding: 6px 12px;
          border-radius: 999px;
          cursor: pointer;
        }
        .chip:hover { background: #e2e8f0; }

        .hidden { display: none; }
        .section-label {
          font-size: 12px;
          font-weight: 700;
          text-transform: uppercase;
          letter-spacing: 0.05em;
          color: var(--muted);
          margin-bottom: 6px;
        }
        .answer-text { font-size: 16px; margin: 0 0 18px; white-space: pre-wrap; }
        .action-box {
          background: var(--green-bg);
          color: var(--green-text);
          border-left: 4px solid #10b981;
          padding: 12px 16px;
          border-radius: 6px;
          margin-bottom: 18px;
          font-size: 14px;
        }
        .sources { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 18px; }
        .source-pill {
          background: #eff6ff;
          color: #1d4ed8;
          border: 1px solid #bfdbfe;
          font-size: 12px;
          font-weight: 600;
          padding: 4px 10px;
          border-radius: 6px;
        }
        .meta-bar {
          display: flex;
          justify-content: space-between;
          align-items: center;
          flex-wrap: wrap;
          gap: 10px;
          padding-top: 14px;
          border-top: 1px solid var(--border);
          font-size: 13px;
          color: var(--muted);
        }
        .pii-badge {
          background: var(--amber-bg);
          color: var(--amber-text);
          padding: 3px 8px;
          border-radius: 6px;
          font-weight: 600;
          font-size: 12px;
        }
        .error-box {
          background: #fef2f2;
          color: #991b1b;
          border: 1px solid #fecaca;
          padding: 14px;
          border-radius: 8px;
          font-size: 14px;
        }
        .toggle-json {
          background: none;
          border: none;
          color: var(--primary);
          cursor: pointer;
          font-size: 13px;
          padding: 0;
          text-decoration: underline;
        }
        pre {
          background: #0f172a;
          color: #e2e8f0;
          padding: 14px;
          border-radius: 8px;
          overflow-x: auto;
          font-size: 12px;
          margin-top: 12px;
        }
      </style>
    </head>
    <body>
      <div class="container">
        <div class="header">
          <span class="badge-top">SQL + RAG + GDPR Guardrail</span>
          <h1>Lavpris24 RetailOps AI</h1>
          <p class="subtitle">Supply Chain & Kategori-Assistent – spørg på tværs af ERP-lagerdata og interne SOP'er.</p>
        </div>

        <div class="card">
          <div class="input-row">
            <input id="q" type="text" placeholder="Stil et spørgsmål om lager, spild eller SOP'er..." onkeydown="if(event.key==='Enter') send()" />
            <button id="btn" class="primary" onclick="send()">Spørg</button>
          </div>
          <div class="examples">
            <button class="chip" onclick="askExample('Hvilke varer har over 5% spild, og hvad siger vores SOP?')">🔥 Spild &gt; 5% + SOP</button>
            <button class="chip" onclick="askExample('Hvilke varer skal genbestilles hos Lavpris24?')">📦 Genbestilling</button>
            <button class="chip" onclick="askExample('Tjek lageret for Lavpris24 og send svar til kontakt@lavpris24.dk eller CPR 123456-7890')">🛡️ Test GDPR-filter</button>
          </div>
        </div>

        <div id="loading" class="card hidden" style="text-align:center; color: var(--muted);">
          Henter ERP-data og søger i interne SOP'er...
        </div>

        <div id="error" class="error-box hidden"></div>

        <div id="result" class="card hidden">
          <div class="section-label">Svar</div>
          <p id="answer" class="answer-text"></p>

          <div class="section-label">Anbefalet handling</div>
          <div id="action" class="action-box"></div>

          <div class="section-label">Kilder brugt (SQL / RAG)</div>
          <div id="sources" class="sources"></div>

          <div class="meta-bar">
            <div>
              Svartid: <strong id="latency"></strong> ms &nbsp;|&nbsp;
              <span id="pii"></span>
            </div>
            <button class="toggle-json" onclick="toggleJson()">Vis/skjul rå JSON</button>
          </div>
          <pre id="raw-json" class="hidden"></pre>
        </div>
      </div>

      <script>
        function askExample(text) {
          document.getElementById('q').value = text;
          send();
        }

        function toggleJson() {
          document.getElementById('raw-json').classList.toggle('hidden');
        }

        async function send() {
          const question = document.getElementById('q').value.trim();
          if (!question) return;

          const btn = document.getElementById('btn');
          const loading = document.getElementById('loading');
          const resultCard = document.getElementById('result');
          const errorBox = document.getElementById('error');

          btn.disabled = true;
          loading.classList.remove('hidden');
          resultCard.classList.add('hidden');
          errorBox.classList.add('hidden');

          try {
            const res = await fetch('/ask', {
              method: 'POST',
              headers: {'Content-Type': 'application/json'},
              body: JSON.stringify({question})
            });
            const text = await res.text();
            if (!res.ok) {
              errorBox.innerText = `Fejl (${res.status}): ${text}`;
              errorBox.classList.remove('hidden');
              return;
            }
            const data = JSON.parse(text);
            document.getElementById('answer').innerText = data.answer;
            document.getElementById('action').innerText = data.recommended_action;

            const sourcesEl = document.getElementById('sources');
            sourcesEl.innerHTML = '';
            (data.sources_used || []).forEach(src => {
              const span = document.createElement('span');
              span.className = 'source-pill';
              span.innerText = src;
              sourcesEl.appendChild(span);
            });

            document.getElementById('latency').innerText = data.latency_ms;
            document.getElementById('pii').innerHTML = data.pii_masked
              ? '<span class="pii-badge">🛡️ PII maskeret (GDPR)</span>'
              : 'Ingen PII detekteret';

            document.getElementById('raw-json').innerText = JSON.stringify(data, null, 2);
            resultCard.classList.remove('hidden');
          } catch (err) {
            errorBox.innerText = 'Netværksfejl: ' + err.message;
            errorBox.classList.remove('hidden');
          } finally {
            btn.disabled = false;
            loading.classList.add('hidden');
          }
        }
      </script>
    </body>
    </html>
    """