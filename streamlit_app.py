"""Root entrypoint for running the Streamlit app."""

import sys
from pathlib import Path

# Ensure src is in Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from dominos_ai.streamlit_app import *
