"""
The estimator now lives in backend/app/services/power_estimator.py (single source of truth).
This file only re-exports it so ml/ scripts that do `from power_estimator import estimate_power` keep working.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
from app.services.power_estimator import estimate_power  # noqa: E402,F401
