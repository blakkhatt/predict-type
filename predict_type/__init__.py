"""
predict-type / pred

Terminal command predictor. Learns from your shell history and suggests
what you're likely to type next.

Cross-platform: Linux, macOS, WSL, Git Bash, and Windows (PowerShell + pwsh).
"""

__version__ = "0.1.0"
__author__ = "Your Name"

from .predictor import (
    Predictor,
    load_history,
    load_histories,
    build_token_model,
    get_default_history,
)

__all__ = [
    "Predictor",
    "load_history",
    "load_histories",
    "build_token_model",
    "get_default_history",
    "__version__",
]
