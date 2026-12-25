"""
Run the tests on a temporary database and data folder.

Settings are read when the app is imported, so the environment is set first.
This keeps the developer's own queryforge.db and data/ untouched.
"""
import os
import shutil
import tempfile

import pytest

_workdir = tempfile.mkdtemp(prefix="queryforge_tests_")
os.environ["DATABASE_URL"] = f"sqlite:///{os.path.join(_workdir, 'test.db')}"
os.environ["DATA_DIRECTORY"] = os.path.join(_workdir, "data")
os.environ["SANDBOX_DIRECTORY"] = os.path.join(_workdir, "sandbox")
os.environ["SYNTHESIZER_OUTPUT_DIR"] = os.path.join(_workdir, "sandbox", "pipelines")
os.environ["GEMINI_API_KEY"] = "test-key"  # never sent: API calls are mocked

from app.core.database import init_database  # noqa: E402
from app.utils.create_sample_data import create_sample_csv_files, create_sample_tables  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def sample_environment():
    """Create the schema and sample data once, remove them afterwards"""
    init_database()
    create_sample_tables()
    create_sample_csv_files()
    yield
    shutil.rmtree(_workdir, ignore_errors=True)
