# ─────────────────────────────────────────────
# sensor_module.py  –  Smoke & temperature reader
# FIXED: accepts optional simulation_mode so readings
#        can be routed consistently through one interface
# ─────────────────────────────────────────────

from config import SMOKE_THRESHOLD, TEMP_THRESHOLD


class SensorModule:
    def __init__(self, arduino_comm, simulation=None):
        self._arduino    = arduino_comm
        self._sim        = simulation   # FIXED: optional SimulationMode instance
        self.smoke_value = 0
        self.temperature = 0.0

    def update(self):
        # FIXED: if simulation is active, read from it; otherwise read from Arduino
        if self._sim:
            self.smoke_value = self._sim.get_smoke()
            self.temperature = self._sim.get_temperature()
        else:
            self.smoke_value, self.temperature = self._arduino.get_sensors()

    def smoke_alert(self):
        return self.smoke_value > SMOKE_THRESHOLD

    def temp_alert(self):
        return self.temperature > TEMP_THRESHOLD

    def get_readings(self):
        return self.smoke_value, self.temperature
