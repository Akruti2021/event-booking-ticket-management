import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.config import settings
from app.database import Base
from app.dependencies import get_db
from app.main import app

engine = create_engine(settings.TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def admin_token(client):
    client.post(
        "/api/auth/register",
        json={
            "name": "Admin User",
            "email": "admin@example.com",
            "password": "password123",
            "role": "ADMIN",
        },
    )
    res = client.post(
        "/api/auth/login",
        json={"email": "admin@example.com", "password": "password123"},
    )
    return res.json()["access_token"]


@pytest.fixture
def user_token(client):
    client.post(
        "/api/auth/register",
        json={
            "name": "Regular User",
            "email": "user@example.com",
            "password": "password123",
            "role": "USER",
        },
    )
    res = client.post(
        "/api/auth/login",
        json={"email": "user@example.com", "password": "password123"},
    )
    return res.json()["access_token"]