"""Shared pytest fixtures."""
import os
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

# Ensure tests don't need a real key and don't accidentally hit the API.
os.environ.setdefault("ANTHROPIC_API_KEY", "test-key-not-real")

from app.main import create_app
from app.services.policy_engine import PolicyEngine


@pytest.fixture
def policy_path() -> str:
    return str(Path(__file__).resolve().parent.parent / "app" / "config" / "policy.json")


@pytest.fixture
def policy_engine(policy_path: str) -> PolicyEngine:
    return PolicyEngine(policy_path)


@pytest.fixture
def mock_claude_service():
    """A MagicMock standing in for ClaudeService.extract()."""
    svc = MagicMock()
    svc.prompt_version = "1.0.0"
    return svc


@pytest.fixture
def app_client(mock_claude_service, policy_engine):
    """A TestClient with claude_service overridden to a mock."""
    app = create_app()

    # Manually drive lifespan, then overwrite the mocked service.
    with TestClient(app) as client:
        app.state.claude_service = mock_claude_service
        app.state.policy_engine = policy_engine
        yield client, mock_claude_service
