"""Rutas comunes: caché de prep_v19.py y librerías de _cargas-v19."""
import os, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
os.environ.setdefault('V19_DIR', '/tmp/v19')
os.environ.setdefault('V19_GEO', os.path.join(os.environ['V19_DIR'], 'geo.pkl'))
sys.path.insert(0, str(AQUI.parents[1] / '_cargas-v19'))
