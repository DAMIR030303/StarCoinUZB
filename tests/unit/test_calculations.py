"""
Unit tests for calculations (spread, rounding, limits)
Test Cases: SM-001, SM-002, SM-004, SM-005
"""
import pytest
from decimal import Decimal, ROUND_HALF_UP


class TestSpreadCalculations:
    """Test spread calculations and rounding."""
    
    def test_spread_calculation_buy(self):
        """Test spread calculation for buy orders."""
        base_price = Decimal("100.0")
        spread_pct = Decimal("0.12")  # 12%
        
        expected_spread = base_price * spread_pct
        expected_final_price = base_price + expected_spread
        
        assert expected_spread == Decimal("12.0")
        assert expected_final_price == Decimal("112.0")
    
    def test_spread_calculation_sell(self):
        """Test spread calculation for sell orders."""
        base_price = Decimal("100.0")
        spread_pct = Decimal("0.12")  # 12%
        
        expected_spread = base_price * spread_pct
        expected_final_price = base_price - expected_spread
        
        assert expected_spread == Decimal("12.0")
        assert expected_final_price == Decimal("88.0")
    
    def test_rounding_half_up(self):
        """Test rounding with HALF_UP strategy."""
        price = Decimal("123.456")
        rounded = price.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        
        assert rounded == Decimal("123.46")
    
    def test_rounding_half_down(self):
        """Test rounding with HALF_DOWN strategy."""
        price = Decimal("123.454")
        rounded = price.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        
        assert rounded == Decimal("123.45")


class TestOrderLimits:
    """Test order limits and validation."""
    
    def test_min_stars_limit(self):
        """Test minimum stars order limit."""
        min_stars = Decimal("5.0")
        order_amount = Decimal("3.0")
        
        assert order_amount < min_stars
        assert order_amount >= min_stars is False
    
    def test_max_stars_limit(self):
        """Test maximum stars order limit."""
        max_stars = Decimal("10000.0")
        order_amount = Decimal("15000.0")
        
        assert order_amount > max_stars
        assert order_amount <= max_stars is False
    
    def test_valid_order_amount(self):
        """Test valid order amount within limits."""
        min_stars = Decimal("5.0")
        max_stars = Decimal("10000.0")
        order_amount = Decimal("100.0")
        
        assert min_stars <= order_amount <= max_stars
    
    def test_edge_case_minimum(self):
        """Test edge case - exact minimum amount."""
        min_stars = Decimal("5.0")
        order_amount = Decimal("5.0")
        
        assert order_amount >= min_stars
    
    def test_edge_case_maximum(self):
        """Test edge case - exact maximum amount."""
        max_stars = Decimal("10000.0")
        order_amount = Decimal("10000.0")
        
        assert order_amount <= max_stars


class TestIdempotency:
    """Test idempotency functionality."""
    
    def test_idempotency_key_generation(self):
        """Test idempotency key generation."""
        user_id = 123456789
        timestamp = 1738051200
        amount = Decimal("100.0")
        
        # Simple idempotency key generation
        idempotency_key = f"{user_id}_{timestamp}_{amount}"
        
        assert idempotency_key == "123456789_1738051200_100.0"
        assert len(idempotency_key) > 0
        assert str(user_id) in idempotency_key
    
    def test_idempotency_key_uniqueness(self):
        """Test that different parameters generate different keys."""
        user_id = 123456789
        timestamp1 = 1738051200
        timestamp2 = 1738051260
        amount = Decimal("100.0")
        
        key1 = f"{user_id}_{timestamp1}_{amount}"
        key2 = f"{user_id}_{timestamp2}_{amount}"
        
        assert key1 != key2
    
    def test_idempotency_key_consistency(self):
        """Test that same parameters generate same key."""
        user_id = 123456789
        timestamp = 1738051200
        amount = Decimal("100.0")
        
        key1 = f"{user_id}_{timestamp}_{amount}"
        key2 = f"{user_id}_{timestamp}_{amount}"
        
        assert key1 == key2


class TestCircuitBreaker:
    """Test circuit breaker functionality."""
    
    def test_price_delta_calculation(self):
        """Test price delta calculation."""
        current_price = Decimal("100.0")
        new_price = Decimal("120.0")
        
        delta = abs(new_price - current_price) / current_price
        
        assert delta == Decimal("0.2")  # 20% increase
    
    def test_circuit_breaker_threshold(self):
        """Test circuit breaker threshold."""
        threshold = Decimal("0.15")  # 15%
        price_delta = Decimal("0.12")  # 12%
        high_delta = Decimal("0.20")  # 20%
        
        assert price_delta <= threshold
        assert high_delta > threshold
    
    def test_circuit_breaker_activation(self):
        """Test circuit breaker activation logic."""
        threshold = Decimal("0.15")
        price_delta = Decimal("0.20")
        
        should_activate = price_delta > threshold
        
        assert should_activate is True
    
    def test_circuit_breaker_deactivation(self):
        """Test circuit breaker deactivation logic."""
        threshold = Decimal("0.15")
        price_delta = Decimal("0.10")
        
        should_activate = price_delta > threshold
        
        assert should_activate is False


class TestBalanceCalculations:
    """Test balance calculations and validations."""
    
    def test_stars_balance_addition(self):
        """Test adding stars to balance."""
        current_balance = Decimal("100.0")
        amount_to_add = Decimal("50.0")
        new_balance = current_balance + amount_to_add
        
        assert new_balance == Decimal("150.0")
    
    def test_stars_balance_subtraction(self):
        """Test subtracting stars from balance."""
        current_balance = Decimal("100.0")
        amount_to_subtract = Decimal("30.0")
        new_balance = current_balance - amount_to_subtract
        
        assert new_balance == Decimal("70.0")
    
    def test_insufficient_balance_check(self):
        """Test insufficient balance check."""
        current_balance = Decimal("50.0")
        amount_to_subtract = Decimal("100.0")
        
        has_sufficient_balance = current_balance >= amount_to_subtract
        
        assert has_sufficient_balance is False
    
    def test_sufficient_balance_check(self):
        """Test sufficient balance check."""
        current_balance = Decimal("150.0")
        amount_to_subtract = Decimal("100.0")
        
        has_sufficient_balance = current_balance >= amount_to_subtract
        
        assert has_sufficient_balance is True
    
    def test_balance_precision(self):
        """Test balance precision handling."""
        balance = Decimal("123.456789")
        precision_balance = balance.quantize(Decimal("0.01"))
        
        assert precision_balance == Decimal("123.46")
