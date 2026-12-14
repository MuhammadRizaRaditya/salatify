"""Service akses sensor kompas perangkat via Plyer."""

from plyer import compass


class CompassService:
    def __init__(self, on_compass=None, on_status=None):
        self.on_compass = on_compass
        self.on_status = on_status
        self._started = False

    def start(self):
        try:
            compass.enable()
            compass.set_callback(self._on_compass)
            self._started = True
            return True
        except Exception as exc:
            if self.on_status:
                self.on_status(f"Kompas tidak tersedia: {exc}")
            return False

    def stop(self):
        try:
            compass.disable()
        except Exception:
            pass
        self._started = False

    def _on_compass(self, bearing):
        # Plyer dapat memberikan bearing sebagai angka atau dict; normalisasi.
        try:
            if isinstance(bearing, dict):
                bearing = bearing.get("bearing", 0)
            bearing = float(bearing)
        except (TypeError, ValueError):
            bearing = 0.0
        bearing = bearing % 360.0
        if self.on_compass:
            self.on_compass(bearing)
