import sys
import os

# Ensure the backend/ directory is on sys.path so `app` is importable
# regardless of which directory pytest or python is invoked from.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
