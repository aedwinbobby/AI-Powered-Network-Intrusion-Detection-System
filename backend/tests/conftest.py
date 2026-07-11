import asyncio
import os
import sys
import pytest
from pathlib import Path
from httpx import AsyncClient, ASGITransport

# Add project root to sys.path
project_root = str(Path(__file__).resolve().parent.parent.parent)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Set test environment variables BEFORE importing app/settings
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///./test_nids.db"
os.environ["SIMULATOR_ENABLED"] = "False"
os.environ["SECRET_KEY"] = "test-secret-key"

from backend.app.main import app
from backend.app.database import engine, Base, async_session


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for each test case."""
    policy = asyncio.get_event_loop_policy()
    res = policy.new_event_loop()
    asyncio.set_event_loop(res)
    yield res
    res.close()


@pytest.fixture(scope="session", autouse=True)
async def setup_db():
    """Setup and teardown the test database."""
    async with engine.begin() as conn:
        # Drop all tables first to start fresh
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    
    # Create default admin user
    from backend.app.services.auth_service import create_default_admin
    async with async_session() as db:
        await create_default_admin(db)

    # Load ML model
    from backend.app.services.prediction_service import prediction_service
    prediction_service.load_model()

    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    # Remove test DB file
    test_db_file = Path("./test_nids.db")
    if test_db_file.exists():
        try:
            test_db_file.unlink()
        except OSError:
            pass


@pytest.fixture
async def db_session():
    """Get a fresh DB session for a test case."""
    async with async_session() as session:
        yield session


@pytest.fixture
async def client():
    """Get an AsyncClient for testing endpoints."""
    # Use ASGITransport for testing FastAPI app directly without starting server
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac
