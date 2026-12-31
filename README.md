# Lavpris24 RetailOps AI – Supply Chain & Kategori-Assistent

![CI Pipeline](https://github.com/davud2635/Lavpris24-retailops-ai/actions/workflows/ci.yml/badge.svg)
![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg)
![Pydantic AI](https://img.shields.io/badge/Agent-Pydantic%20AI-E92063.svg)

En produktionsklar AI-assistent og REST API bygget til detailhandel, engros, foodservice og logistik. Løsningen giver indkøbere og supply chain-analytikere adgang til at stille spørgsmål på tværs af **strukturerede ERP-data (SQL)** og **ustrukturerede interne dokumenter (RAG)** – med indbygget GDPR-maskering, kortbaseret web-UI, struktureret output og automatiseret CI/CD.

* **Live Demo:** [Åbn Lavpris24 RetailOps AI](https://lavpris24-retailops-ai.onrender.com) *(Kører på Render Free Tier – første kald efter 15 min. inaktivitet tager ca. 30–50 sek. om at vågne)*
* **Swagger API-dokumentation:** [Åbn Swagger Docs](https://lavpris24-retailops-ai.onrender.com/docs)
* **Health Check:** [Tjek API-status](/health → https://lavpris24-retailops-ai.onrender.com/health)

---

## Forretningsværdi

I detail- og logistikdrift er kritisk viden typisk opdelt mellem ERP-tabeller (lager, salg, svind) og interne dokumenter (nedskrivningsregler, genbestillings-SOP'er).

* **Reduktion af madspild:** Finder automatisk varer med højt ugentligt svind på tværs af kæder og kobler tallene direkte til interne nedskrivnings-SOP'er.
* **Hurtigere genbestilling:** Identificerer varer, hvor lagerbeholdningen er lavere end ugentligt salg, og foreslår konkrete handlinger baseret på sikkerhedslager-regler.
* **Sporbare svar uden gætterier:** Agenten bruger eksplicitte tools (SQL + RAG) og returnerer altid valideret JSON med kildehenvisninger (`SKU`-numre og `SOP`-ID'er) samt en anbefalet handling.

---

## Arkitektur

```text
Bruger (Web UI / Eksternt System)
              │
              ▼
    FastAPI Backend (/ask)
              │
              ├──► 1. GDPR Guardrail (app/guardrails.py)
              │       Maskerer CPR-numre & e-mails før LLM-kald
              │
              ├──► 2. Pydantic AI Agent (app/agent.py – Gemini 2.5 Flash)
              │         ├──► Tool 1: ERP SQL-opslag (app/database.py – SQLite)
              │         └──► Tool 2: Semantisk RAG (app/rag.py – Gemini Embeddings)
              │
              └──► 3. Monitorering & Struktureret Output
                      Pydantic-skema, latency_ms, pii_masked, sources_used
```

### Tech Stack
* **Backend & UI:** Python 3.12, FastAPI, Uvicorn, ren HTML/CSS/JS (kortbaseret UI med 1-kliks demoscenarier og rå JSON-visning)
* **AI & Agenter:** Pydantic AI (`google-gla:gemini-2.5-flash`), Google GenAI SDK (`gemini-embedding-001`)
* **Data & RAG:** SQLite (mock ERP-database), NumPy (cosine similarity vektor-søgning)
* **Kvalitet & Drift:** Pytest, Ruff (linting), Docker, GitHub Actions (CI), Render (Cloud Deployment)

---

## AI-Governance, Sikkerhed & GDPR

* **PII-maskering før eksterne modelkald:** `app/guardrails.py` scanner og maskerer automatisk danske CPR-numre og e-mailadresser (`[REDACTED_CPR]`, `[REDACTED_EMAIL]`), før teksten sendes til sprogmodellen.
* **Audit-logging & monitorering:** Alle forespørgsler logges med svartid (`latency_ms`), PII-status (`pii_masked`) og de præcise datakilder (`sources_used`).
* **Sikker dataadgang:** Agenten har kun read-only adgang via parameteriserede SQL-funktioner – ingen fri SQL-generering og ingen risiko for utilsigtede ændringer i ERP-data.

---

## Lokal opsætning & Test

### 1. Klon repo og installer afhængigheder
```bash
git clone [https://github.com/davud2635/Lavpris24-retailops-ai.git](https://github.com/davud2635/Lavpris24-retailops-ai.git)
cd Lavpris24-retailops-ai
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Miljøvariabler
Opret en `.env`-fil i roden (se `.env.example`):
```text
GOOGLE_API_KEY=din-gemini-api-noegle
GEMINI_API_KEY=din-gemini-api-noegle
```

### 3. Kør lokalt
```bash
uvicorn app.main:app --reload
```
Åbn `http://127.0.0.1:8000` for demo-UI eller `http://127.0.0.1:8000/docs` for Swagger API.

### 4. Kør linting og tests
```bash
ruff check app tests
pytest
```

### 5. Kør med Docker
```bash
docker build -t lavpris24-retailops-ai .
docker run -p 8000:8000 --env-file .env lavpris24-retailops-ai
```

---

## Vejen til Enterprise-skala
* **Dataplatform:** Udskift SQLite i `app/database.py` med **Databricks SQL** eller **Azure SQL** uden at ændre agent- eller API-laget.
* **Vektordatabase:** Udskift NumPy-søgning i `app/rag.py` med **Databricks Vector Search** eller **Azure AI Search**.
* **Adgangsstyring:** Tilføj **Microsoft Entra ID (Azure AD)** OAuth2 på FastAPI-endpoints for rollebaseret adgang på kædeniveau.
* **Evaluering:** Udvid CI-pipelinen med automatiseret LLM-as-a-judge evaluering til løbende måling af nøjagtighed og omkostninger.
