from app.services.financial_engine import build_forecast


class FinanceAgent:
    def run(self, idea: dict) -> dict:
        return build_forecast(idea)
