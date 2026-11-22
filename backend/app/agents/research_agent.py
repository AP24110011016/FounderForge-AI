from app.services.competitor_engine import build_competitors
from app.services.market_research import build_market


class ResearchAgent:
    def run(self, idea: dict) -> dict:
        return {"market": build_market(idea), "competitors": build_competitors(idea)}
