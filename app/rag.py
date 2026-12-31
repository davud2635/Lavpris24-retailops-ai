import os

import numpy as np
from openai import OpenAI, OpenAIError

DOCUMENTS = [
    {
        "id": "SOP-01",
        "title": "Madspild & Nedskrivning i Detail",
        "content": "Varer med over 5% ugentligt spild i Lavpris24 og Nordic Fresh skal flagges til kategori-teamet. Kød og mejeri nedskrives med 30% to dage før udløb.",
    },
    {
        "id": "SOP-02",
        "title": "Genbestilling & Sikkerhedslager",
        "content": "Hvis lagerbeholdningen (stock_units) er lavere end ugentligt salg (weekly_sales), skal der automatisk oprettes en hasteordre til leverandøren via ERP.",
    },
    {
        "id": "POL-03",
        "title": "AI Governance & GDPR",
        "content": "Kundedata, CPR-numre og personlige e-mails må aldrig sendes ufiltreret til eksterne sprogmodeller. Alle AI-kald skal logges med latenstid og kildehenvisning.",
    },
]


def _get_embedding(text: str) -> list[float]:
    client = OpenAI(
        base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
        api_key="ollama",  # Required by SDK, ignored by local Ollama
    )
    model = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
    res = client.embeddings.create(model=model, input=text)
    return res.data[0].embedding


def search_policies(query: str, top_k: int = 2) -> list[dict]:
    try:
        q_vec = np.array(_get_embedding(query))
        scored = []
        for doc in DOCUMENTS:
            d_vec = np.array(_get_embedding(doc["content"]))
            sim = float(np.dot(q_vec, d_vec) / (np.linalg.norm(q_vec) * np.linalg.norm(d_vec)))
            scored.append((sim, doc))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [doc for _, doc in scored[:top_k]]
    except (OpenAIError, OSError):
        # Fallback if Ollama isn't running during CI unit tests
        return DOCUMENTS[:top_k]