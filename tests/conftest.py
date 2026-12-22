import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest


def pytest_configure(config):
    config.addinivalue_line("markers", "slow: rechnet Regeln oder Schranken neu (läuft in der CI mit)")


@pytest.fixture(scope="session")
def aufgaben():
    import pov_daten as D
    return D.lade_aufgaben()


@pytest.fixture(scope="session")
def studie():
    import pov_daten as D
    return D.lade_studie()


@pytest.fixture(scope="session")
def gross():
    import pov_daten as D
    return D.lade_gross()


@pytest.fixture(scope="session")
def raster():
    import pov_daten as D
    return D.lade_raster()
