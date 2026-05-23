# ─────────────────────────────────────────────
# decision_engine.py  –  2-out-of-3 fire confirmation
# ─────────────────────────────────────────────


class DecisionEngine:
    def __init__(self):
        self.fire_confirmed = False
        self.active_signals = []

    def evaluate(self, ai_fire, smoke_alert, temp_alert):
        """
        Returns True when at least 2 of 3 signals indicate fire.
        """
        signals = {
            "AI Vision":    ai_fire,
            "Smoke":        smoke_alert,
            "Temperature":  temp_alert,
        }
        self.active_signals = [k for k, v in signals.items() if v]
        self.fire_confirmed = len(self.active_signals) >= 2
        return self.fire_confirmed

    def status(self):
        return self.fire_confirmed, self.active_signals
