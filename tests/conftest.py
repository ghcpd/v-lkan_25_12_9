"""Test configuration: ensure project root is on sys.path for imports."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    # Prepend so tests import the local package 'src'
    sys.path.insert(0, str(ROOT))
