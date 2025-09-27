"""
Integration tests for Stars Market functionality
Test Cases: SM-001, SM-002, SM-003, SM-004, SM-005
"""
import pytest
from decimal import Decimal
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from src.main import app


class TestStarsBuyFlow:
    """Test Stars buying flow integration."""
    
    def test_buy_stars_minimal_amount(self, client: TestClient, test_user_data):
        """Test buy stars with minimal amount - SM-001"""
        with patch('src.services.stars_api.get_current_price', return_value=Decimal("100.0")):
            with patch('src.services.payments.create_payment', return_value={"payment_id": "test_001", "status": "pending"}):
                with patch('src.services.stars_api.buy_stars', return_value={"status": "success", "stars": 10.0}):
                    with patch('src.db.supabase_client.update_user_balance') as mock_update:
                        mock_update.return_value = {"stars_balance": 110.0}
                        
                        response = client.post(
                            "/api/stars/buy",
                            json={
                                "user_id": test_user_data["tg_id"],
                                "amount_uzs": 1000.0,
                                "idempotency_key": "test_key_001"
                            }
                        )
                        
                        assert response.status_code == 200
                        response_data = response.json()
                        assert response_data["status"] == "success"
                        assert "payment_id" in response_data
                        assert "stars_amount" in response_data
    
    def test_buy_stars_maximal_amount_exceeded(self, client: TestClient, test_user_data):
        """Test buy stars exceeding maximum amount - SM-002"""
        with patch('src.services.stars_api.get_current_price', return_value=Decimal("100.0")):
            response = client.post(
                "/api/stars/buy",
                json={
                    "user_id": test_user_data["tg_id"],
                    "amount_uzs": 150000.0,  # Exceeds max limit
                    "idempotency_key": "test_key_002"
                }
            )
            
            assert response.status_code == 400
            response_data = response.json()
            assert "error" in response_data
            assert "limit" in response_data["error"].lower()
    
    def test_buy_stars_below_minimum(self, client: TestClient, test_user_data):
        """Test buy stars below minimum amount."""
        with patch('src.services.stars_api.get_current_price', return_value=Decimal("100.0")):
            response = client.post(
                "/api/stars/buy",
                json={
                    "user_id": test_user_data["tg_id"],
                    "amount_uzs": 100.0,  # Below minimum
                    "idempotency_key": "test_key_003"
                }
            )
            
            assert response.status_code == 400
            response_data = response.json()
            assert "error" in response_data
            assert "minimum" in response_data["error"].lower()
    
    def test_buy_stars_idempotency(self, client: TestClient, test_user_data):
        """Test buy stars idempotency - SM-004"""
        with patch('src.services.stars_api.get_current_price', return_value=Decimal("100.0")):
            with patch('src.services.payments.create_payment', return_value={"payment_id": "test_001", "status": "pending"}):
                with patch('src.services.stars_api.buy_stars', return_value={"status": "success", "stars": 10.0}):
                    with patch('src.db.supabase_client.update_user_balance', return_value={"stars_balance": 110.0}):
                        # First request
                        response1 = client.post(
                            "/api/stars/buy",
                            json={
                                "user_id": test_user_data["tg_id"],
                                "amount_uzs": 1000.0,
                                "idempotency_key": "test_idempotency_key"
                            }
                        )
                        
                        # Second request with same idempotency key
                        response2 = client.post(
                            "/api/stars/buy",
                            json={
                                "user_id": test_user_data["tg_id"],
                                "amount_uzs": 1000.0,
                                "idempotency_key": "test_idempotency_key"
                            }
                        )
                        
                        assert response1.status_code == 200
                        assert response2.status_code == 200
                        
                        # Should return same result for both requests
                        assert response1.json() == response2.json()
    
    def test_buy_stars_circuit_breaker_activation(self, client: TestClient, test_user_data):
        """Test circuit breaker activation on price delta - SM-005"""
        with patch('src.services.stars_api.get_current_price', return_value=Decimal("150.0")):  # 50% price increase
            response = client.post(
                "/api/stars/buy",
                json={
                    "user_id": test_user_data["tg_id"],
                    "amount_uzs": 1000.0,
                    "idempotency_key": "test_key_005"
                }
            )
            
            assert response.status_code == 503  # Service unavailable
            response_data = response.json()
            assert "error" in response_data
            assert "circuit" in response_data["error"].lower() or "unavailable" in response_data["error"].lower()


class TestStarsSellFlow:
    """Test Stars selling flow integration."""
    
    def test_sell_stars_sufficient_balance(self, client: TestClient, test_user_data):
        """Test sell stars with sufficient balance - SM-003"""
        with patch('src.services.stars_api.get_current_price', return_value=Decimal("100.0")):
            with patch('src.db.supabase_client.get_user_balance', return_value={"stars_balance": 100.0}):
                with patch('src.services.stars_api.sell_stars', return_value={"status": "success", "uzs_amount": 10000.0}):
                    with patch('src.services.payments.create_payout', return_value={"payout_id": "test_payout_001"}):
                        with patch('src.db.supabase_client.update_user_balance') as mock_update:
                            mock_update.return_value = {"stars_balance": 0.0, "uzs_balance": 10000.0}
                            
                            response = client.post(
                                "/api/stars/sell",
                                json={
                                    "user_id": test_user_data["tg_id"],
                                    "amount_stars": 100.0,
                                    "idempotency_key": "test_sell_key_001"
                                }
                            )
                            
                            assert response.status_code == 200
                            response_data = response.json()
                            assert response_data["status"] == "success"
                            assert "payout_id" in response_data
                            assert "uzs_amount" in response_data
    
    def test_sell_stars_insufficient_balance(self, client: TestClient, test_user_data):
        """Test sell stars with insufficient balance."""
        with patch('src.services.stars_api.get_current_price', return_value=Decimal("100.0")):
            with patch('src.db.supabase_client.get_user_balance', return_value={"stars_balance": 50.0}):
                response = client.post(
                    "/api/stars/sell",
                    json={
                        "user_id": test_user_data["tg_id"],
                        "amount_stars": 100.0,  # More than available
                        "idempotency_key": "test_sell_key_002"
                    }
                )
                
                assert response.status_code == 400
                response_data = response.json()
                assert "error" in response_data
                assert "insufficient" in response_data["error"].lower()
    
    def test_sell_stars_payout_processing(self, client: TestClient, test_user_data):
        """Test sell stars payout processing."""
        with patch('src.services.stars_api.get_current_price', return_value=Decimal("100.0")):
            with patch('src.db.supabase_client.get_user_balance', return_value={"stars_balance": 100.0}):
                with patch('src.services.stars_api.sell_stars', return_value={"status": "success", "uzs_amount": 10000.0}):
                    with patch('src.services.payments.create_payout') as mock_payout:
                        mock_payout.return_value = {
                            "payout_id": "test_payout_001",
                            "status": "processing",
                            "estimated_time": "1-3 business days"
                        }
                        
                        response = client.post(
                            "/api/stars/sell",
                            json={
                                "user_id": test_user_data["tg_id"],
                                "amount_stars": 100.0,
                                "idempotency_key": "test_sell_key_003"
                            }
                        )
                        
                        assert response.status_code == 200
                        assert mock_payout.called


class TestPriceCalculationIntegration:
    """Test price calculation integration."""
    
    def test_price_calculation_with_spread(self, client: TestClient):
        """Test price calculation with spread applied."""
        with patch('src.services.stars_api.get_current_price', return_value=Decimal("100.0")):
            response = client.get("/api/prices/current")
            
            assert response.status_code == 200
            response_data = response.json()
            
            assert "buy_price" in response_data
            assert "sell_price" in response_data
            
            # Buy price should be higher (spread added)
            # Sell price should be lower (spread subtracted)
            buy_price = Decimal(str(response_data["buy_price"]))
            sell_price = Decimal(str(response_data["sell_price"]))
            
            assert buy_price > sell_price
    
    def test_price_calculation_rounding(self, client: TestClient):
        """Test price calculation rounding."""
        with patch('src.services.stars_api.get_current_price', return_value=Decimal("123.456")):
            response = client.get("/api/prices/current")
            
            assert response.status_code == 200
            response_data = response.json()
            
            buy_price = response_data["buy_price"]
            sell_price = response_data["sell_price"]
            
            # Prices should be rounded to 2 decimal places
            assert len(str(buy_price).split('.')[-1]) <= 2
            assert len(str(sell_price).split('.')[-1]) <= 2
    
    def test_price_cache_invalidation(self, client: TestClient):
        """Test price cache invalidation."""
        with patch('src.services.stars_api.get_current_price', return_value=Decimal("100.0")) as mock_price:
            # First request
            response1 = client.get("/api/prices/current")
            assert response1.status_code == 200
            
            # Second request should use cache
            response2 = client.get("/api/prices/current")
            assert response2.status_code == 200
            
            # Price should be called only once due to caching
            assert mock_price.call_count == 1


class TestOrderStatusMachine:
    """Test order status state machine."""
    
    def test_order_status_created_to_processing(self, client: TestClient, test_user_data):
        """Test order status transition from created to processing."""
        with patch('src.services.ledger.create_order', return_value={"order_id": "test_order_001", "status": "created"}):
            with patch('src.services.ledger.update_order_status', return_value={"status": "processing"}) as mock_update:
                # Create order
                response1 = client.post(
                    "/api/orders",
                    json={
                        "user_id": test_user_data["tg_id"],
                        "type": "buy",
                        "amount": 1000.0,
                        "currency": "UZS"
                    }
                )
                
                assert response1.status_code == 201
                
                # Update status to processing
                response2 = client.patch(
                    f"/api/orders/test_order_001/status",
                    json={"status": "processing"}
                )
                
                assert response2.status_code == 200
                assert mock_update.called
    
    def test_order_status_processing_to_done(self, client: TestClient):
        """Test order status transition from processing to done."""
        with patch('src.services.ledger.update_order_status', return_value={"status": "done"}) as mock_update:
            response = client.patch(
                "/api/orders/test_order_001/status",
                json={"status": "done"}
            )
            
            assert response.status_code == 200
            assert mock_update.called
    
    def test_order_status_processing_to_failed(self, client: TestClient):
        """Test order status transition from processing to failed."""
        with patch('src.services.ledger.update_order_status', return_value={"status": "failed"}) as mock_update:
            response = client.patch(
                "/api/orders/test_order_001/status",
                json={"status": "failed"}
            )
            
            assert response.status_code == 200
            assert mock_update.called
    
    def test_order_status_invalid_transition(self, client: TestClient):
        """Test invalid order status transition."""
        with patch('src.services.ledger.update_order_status') as mock_update:
            mock_update.side_effect = ValueError("Invalid status transition")
            
            response = client.patch(
                "/api/orders/test_order_001/status",
                json={"status": "invalid_status"}
            )
            
            assert response.status_code == 400
