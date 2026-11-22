from app.services.validator import score_idea


class ProductAgent:
    def run(self, idea: dict, competitors: dict) -> dict:
        return score_idea(idea, competitors["rows"])
