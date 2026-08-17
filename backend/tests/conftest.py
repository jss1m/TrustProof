import os
os.environ["TRUSTPROOF_AUTH_REQUIRED"] = "true"

import asyncio
import httpx
import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.main import create_app


@pytest.fixture
def db():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    @event.listens_for(engine, "connect")
    def fk_on(connection, _):
        connection.execute("PRAGMA foreign_keys=ON")
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine, expire_on_commit=False)()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture
def client(db):
    app = create_app(initialize_database=False)
    async def override_db():
        return db
    app.dependency_overrides[get_db] = override_db

    class SyncASGIClient:
        def request(self, method, path, **kwargs):
            async def call():
                transport = httpx.ASGITransport(app=app, raise_app_exceptions=False)
                async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as async_client:
                    return await async_client.request(method, path, **kwargs)
            return asyncio.run(call())

        def get(self, path, **kwargs):
            return self.request("GET", path, **kwargs)

        def post(self, path, **kwargs):
            return self.request("POST", path, **kwargs)

    yield SyncASGIClient()


@pytest.fixture
def commander_headers():
    return {"Authorization": "Bearer demo-commander-token"}


@pytest.fixture
def analyst_headers():
    return {"Authorization": "Bearer demo-analyst-token"}


@pytest.fixture
def auditor_headers():
    return {"Authorization": "Bearer demo-auditor-token"}


@pytest.fixture
def admin_headers():
    return {"Authorization": "Bearer demo-admin-token"}
