import os

from pydantic import BaseModel
from pydantic_ai import Agent
from pydantic_ai.models.ollama import OllamaModel
from pydantic_ai.providers.ollama import OllamaProvider

from app.database import query_inventory
from app.rag import search_policies


class AgentResponse(BaseModel):
    answer: str
    sources_used: list[str]
    recommended_action: str

ollama_model = OllamaModel(
    model_name=os.getenv("OLLAMA_MODEL", "qwen3:4b"),
    provider=OllamaProvider(
        base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
    ),
)

ops_agent = Agent(
    ollama_model,
    output_type=AgentResponse,
    system_prompt=(
        "Du er en pragmatisk AI-assistent for Lavpris24 og tilknyttede detail-, foodservice- og logistikenheder. "
        "Brug ALTID dine tools til at hente faktiske tal fra ERP-databasen og regler fra interne SOP'er. "
        "Gæt aldrig på tal. Angiv altid hvilke kilder (SKU'er eller SOP-ID'er) du brugte."
    ),
)

@ops_agent.tool_plain
def fetch_erp_inventory(chain: str | None = None, min_waste_pct: float = 0.0) -> list[dict]:
    """Henter lager-, salgs- og spilddata fra ERP-databasen."""
    return query_inventory(chain=chain, min_waste_pct=min_waste_pct)

@ops_agent.tool_plain
def fetch_company_policies(query: str) -> list[dict]:
    """Søger semantisk i interne politikker og SOP'er (RAG)."""
    return search_policies(query=query)