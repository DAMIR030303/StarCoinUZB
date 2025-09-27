"""
Pytest configuration and fixtures for StarCoinUZB_bot tests
"""
import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient
from aiogram import Bot, Dispatcher
from src.main import app
from src.config import settings


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def client():
    """FastAPI test client."""
    return TestClient(app)


@pytest.fixture
def mock_bot():
    """Mock Telegram bot."""
    bot = AsyncMock(spec=Bot)
    bot.token = "test_token"
    return bot


@pytest.fixture
def mock_dispatcher():
    """Mock Aiogram dispatcher."""
    dp = AsyncMock(spec=Dispatcher)
    return dp


@pytest.fixture
def test_user_data():
    """Test user data fixture."""
    return {
        "tg_id": 123456789,
        "username": "testuser",
        "first_name": "Test",
        "last_name": "User",
        "language_code": "uz",
        "stars_balance": 100.0,
        "uzs_balance": 0.0,
        "is_admin": False,
        "is_blocked": False
    }


@pytest.fixture
def test_payment_data():
    """Test payment data fixture."""
    return {
        "id": "test_payment_001",
        "user_id": 123456789,
        "amount": 1000.0,
        "currency": "UZS",
        "status": "pending",
        "payment_method": "payme",
        "external_id": "payme_test_001",
        "created_at": "2025-01-27T10:00:00Z"
    }


@pytest.fixture
def test_contest_data():
    """Test contest data fixture."""
    return {
        "id": "test_contest_001",
        "title": "Test Contest",
        "description": "Test contest description",
        "entry_price_stars": 10.0,
        "entry_price_uzs": 1000.0,
        "max_participants": 100,
        "start_date": "2025-01-27T10:00:00Z",
        "end_date": "2025-01-30T10:00:00Z",
        "status": "active",
        "banner_url": "https://example.com/banner.jpg"
    }


@pytest.fixture
def test_referral_data():
    """Test referral data fixture."""
    return {
        "referrer_id": 123456789,
        "referred_id": 987654321,
        "referral_code": "REF123",
        "reward_amount": 50.0,
        "status": "pending",
        "created_at": "2025-01-27T10:00:00Z"
    }


@pytest.fixture
def mock_supabase():
    """Mock Supabase client."""
    supabase = MagicMock()
    supabase.table.return_value = supabase
    supabase.select.return_value = supabase
    supabase.insert.return_value = supabase
    supabase.update.return_value = supabase
    supabase.delete.return_value = supabase
    supabase.execute.return_value = MagicMock(data=[])
    return supabase


@pytest.fixture
def mock_payme_webhook():
    """Mock Payme webhook data."""
    return {
        "id": "test_payme_001",
        "method": "receipts.pay",
        "params": {
            "id": "test_payme_001",
            "account": {
                "order_id": "test_order_001"
            },
            "amount": 100000,
            "time": 1738051200000
        }
    }


@pytest.fixture
def mock_click_webhook():
    """Mock Click webhook data."""
    return {
        "click_trans_id": "test_click_001",
        "service_id": "test_service",
        "merchant_trans_id": "test_order_001",
        "amount": 1000.0,
        "action": "1",
        "sign_time": "1738051200",
        "sign_string": "test_signature"
    }
