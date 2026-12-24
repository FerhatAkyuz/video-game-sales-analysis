import sys
import warnings
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
warnings.filterwarnings("ignore", category=FutureWarning)


@pytest.fixture(scope="session")
def df():
    from vgsales.data import build_dataset
    return build_dataset()
