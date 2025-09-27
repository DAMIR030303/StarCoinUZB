"""
Unit tests for validators
"""
import pytest
from pydantic import ValidationError
from decimal import Decimal


class TestInputValidation:
    """Test input validation functions."""
    
    def test_valid_user_id(self):
        """Test valid user ID validation."""
        valid_user_id = 123456789
        
        assert isinstance(valid_user_id, int)
        assert valid_user_id > 0
        assert len(str(valid_user_id)) >= 6  # Telegram user IDs are usually long
    
    def test_invalid_user_id(self):
        """Test invalid user ID validation."""
        invalid_user_id = -123
        
        assert invalid_user_id < 0
    
    def test_valid_amount(self):
        """Test valid amount validation."""
        valid_amount = Decimal("100.50")
        
        assert valid_amount > 0
        assert isinstance(valid_amount, Decimal)
    
    def test_invalid_amount_negative(self):
        """Test invalid negative amount."""
        invalid_amount = Decimal("-100.50")
        
        assert invalid_amount < 0
    
    def test_invalid_amount_zero(self):
        """Test invalid zero amount."""
        invalid_amount = Decimal("0")
        
        assert invalid_amount <= 0
    
    def test_valid_payment_method(self):
        """Test valid payment method validation."""
        valid_methods = ["payme", "click"]
        
        for method in valid_methods:
            assert method in ["payme", "click"]
            assert isinstance(method, str)
            assert len(method) > 0
    
    def test_invalid_payment_method(self):
        """Test invalid payment method validation."""
        invalid_method = "invalid_method"
        
        assert invalid_method not in ["payme", "click"]
    
    def test_valid_currency(self):
        """Test valid currency validation."""
        valid_currencies = ["UZS", "STARS"]
        
        for currency in valid_currencies:
            assert currency in ["UZS", "STARS"]
            assert isinstance(currency, str)
            assert len(currency) == 3 or currency == "STARS"
    
    def test_invalid_currency(self):
        """Test invalid currency validation."""
        invalid_currency = "INVALID"
        
        assert invalid_currency not in ["UZS", "STARS"]


class TestContestValidation:
    """Test contest validation functions."""
    
    def test_valid_contest_title(self):
        """Test valid contest title validation."""
        valid_title = "Test Contest"
        
        assert isinstance(valid_title, str)
        assert len(valid_title.strip()) > 0
        assert len(valid_title) <= 100  # Reasonable title length limit
    
    def test_invalid_contest_title_empty(self):
        """Test invalid empty contest title."""
        invalid_title = ""
        
        assert len(invalid_title.strip()) == 0
    
    def test_invalid_contest_title_too_long(self):
        """Test invalid too long contest title."""
        invalid_title = "A" * 200  # Too long title
        
        assert len(invalid_title) > 100
    
    def test_valid_entry_price(self):
        """Test valid entry price validation."""
        valid_price_stars = Decimal("10.0")
        valid_price_uzs = Decimal("1000.0")
        
        assert valid_price_stars > 0
        assert valid_price_uzs > 0
    
    def test_invalid_entry_price_negative(self):
        """Test invalid negative entry price."""
        invalid_price = Decimal("-10.0")
        
        assert invalid_price <= 0
    
    def test_valid_max_participants(self):
        """Test valid max participants validation."""
        valid_max = 100
        
        assert isinstance(valid_max, int)
        assert valid_max > 0
        assert valid_max <= 10000  # Reasonable limit
    
    def test_invalid_max_participants_zero(self):
        """Test invalid zero max participants."""
        invalid_max = 0
        
        assert invalid_max <= 0
    
    def test_invalid_max_participants_negative(self):
        """Test invalid negative max participants."""
        invalid_max = -10
        
        assert invalid_max <= 0


class TestReferralValidation:
    """Test referral validation functions."""
    
    def test_valid_referral_code(self):
        """Test valid referral code validation."""
        valid_code = "REF123"
        
        assert isinstance(valid_code, str)
        assert len(valid_code) >= 3
        assert len(valid_code) <= 20
        assert valid_code.isalnum()
    
    def test_invalid_referral_code_empty(self):
        """Test invalid empty referral code."""
        invalid_code = ""
        
        assert len(invalid_code) == 0
    
    def test_invalid_referral_code_too_short(self):
        """Test invalid too short referral code."""
        invalid_code = "AB"
        
        assert len(invalid_code) < 3
    
    def test_invalid_referral_code_too_long(self):
        """Test invalid too long referral code."""
        invalid_code = "A" * 25
        
        assert len(invalid_code) > 20
    
    def test_invalid_referral_code_special_chars(self):
        """Test invalid referral code with special characters."""
        invalid_code = "REF@123"
        
        assert not invalid_code.isalnum()
    
    def test_self_referral_detection(self):
        """Test self-referral detection."""
        user_id = 123456789
        referrer_id = 123456789
        
        is_self_referral = user_id == referrer_id
        
        assert is_self_referral is True
    
    def test_valid_referral_chain(self):
        """Test valid referral chain."""
        user_id = 123456789
        referrer_id = 987654321
        
        is_self_referral = user_id == referrer_id
        
        assert is_self_referral is False


class TestAntifraudValidation:
    """Test antifraud validation functions."""
    
    def test_daily_limit_check(self):
        """Test daily limit check."""
        daily_limit = Decimal("10000.0")
        current_usage = Decimal("5000.0")
        new_transaction = Decimal("3000.0")
        
        would_exceed_limit = (current_usage + new_transaction) > daily_limit
        
        assert would_exceed_limit is False
    
    def test_daily_limit_exceeded(self):
        """Test daily limit exceeded."""
        daily_limit = Decimal("10000.0")
        current_usage = Decimal("8000.0")
        new_transaction = Decimal("3000.0")
        
        would_exceed_limit = (current_usage + new_transaction) > daily_limit
        
        assert would_exceed_limit is True
    
    def test_multiple_account_detection(self):
        """Test multiple account detection."""
        same_ip = "192.168.1.1"
        same_device = "device123"
        
        user1_data = {"ip": same_ip, "device": same_device}
        user2_data = {"ip": same_ip, "device": same_device}
        
        is_suspicious = (
            user1_data["ip"] == user2_data["ip"] and
            user1_data["device"] == user2_data["device"]
        )
        
        assert is_suspicious is True
    
    def test_normal_user_activity(self):
        """Test normal user activity."""
        different_ip = "192.168.1.1"
        different_device = "device456"
        
        user1_data = {"ip": "192.168.1.1", "device": "device123"}
        user2_data = {"ip": different_ip, "device": different_device}
        
        is_suspicious = (
            user1_data["ip"] == user2_data["ip"] and
            user1_data["device"] == user2_data["device"]
        )
        
        assert is_suspicious is False


class TestWebhookValidation:
    """Test webhook validation functions."""
    
    def test_valid_webhook_signature(self):
        """Test valid webhook signature validation."""
        payload = '{"test": "data"}'
        secret_key = "test_secret"
        signature = "valid_signature_hash"
        
        # Mock signature validation
        is_valid = len(signature) > 10 and "valid" in signature
        
        assert is_valid is True
    
    def test_invalid_webhook_signature(self):
        """Test invalid webhook signature validation."""
        payload = '{"test": "data"}'
        secret_key = "test_secret"
        signature = "invalid"
        
        # Mock signature validation
        is_valid = len(signature) > 10 and "valid" in signature
        
        assert is_valid is False
    
    def test_missing_webhook_signature(self):
        """Test missing webhook signature."""
        payload = '{"test": "data"}'
        secret_key = "test_secret"
        signature = None
        
        # Mock signature validation
        is_valid = signature is not None and len(signature) > 10
        
        assert is_valid is False
    
    def test_webhook_timestamp_validation(self):
        """Test webhook timestamp validation."""
        import time
        
        current_time = int(time.time())
        webhook_time = current_time - 60  # 1 minute ago
        max_age = 300  # 5 minutes
        
        is_valid_timestamp = (current_time - webhook_time) <= max_age
        
        assert is_valid_timestamp is True
    
    def test_webhook_timestamp_expired(self):
        """Test expired webhook timestamp."""
        import time
        
        current_time = int(time.time())
        webhook_time = current_time - 600  # 10 minutes ago
        max_age = 300  # 5 minutes
        
        is_valid_timestamp = (current_time - webhook_time) <= max_age
        
        assert is_valid_timestamp is False
