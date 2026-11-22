from app.services.roadmap_generator import build_roadmap


class StrategyAgent:
    def run(self, idea: dict, validation: dict) -> list:
        return build_roadmap(idea, validation)
