"""
End-to-End tests for complete user flows
Test Cases: UAT-01, UAT-02, UAT-03, UAT-04, UAT-05
"""
import pytest
import asyncio
from decimal import Decimal
from unittest.mock import patch, MagicMock, AsyncMock
from fastapi.testclient import TestClient
from aiogram import Bot, Dispatcher
from aiogram.types import Message, User, Chat
from src.main import app


class TestCompleteBuyFlow:
    """Test complete Stars buying flow - UAT-01"""
    
    @pytest.mark.asyncio
    async def test_complete_buy_flow_with_contest_entry(self, client: TestClient, test_user_data, test_contest_data):
        """Test complete flow: buy stars -> update balance -> enter contest - UAT-01"""
        
        # Step 1: User buys 20 stars via Payme
        with patch('src.services.stars_api.get_current_price', return_value=Decimal("100.0")):
            with patch('src.services.payments.create_payment', return_value={"payment_id": "payme_001", "status": "pending"}):
                buy_response = client.post(
                    "/api/stars/buy",
                    json={
                        "user_id": test_user_data["tg_id"],
                        "amount_uzs": 2000.0,  # 20 stars worth
                        "idempotency_key": "buy_flow_001"
                    }
                )
                
                assert buy_response.status_code == 200
                payment_data = buy_response.json()
                assert payment_data["status"] == "success"
                assert "payment_id" in payment_data
        
        # Step 2: Payme webhook confirms payment
        payme_webhook_data = {
            "id": "payme_001",
            "method": "receipts.pay",
            "params": {
                "id": "payme_001",
                "account": {"order_id": payment_data["payment_id"]},
                "amount": 200000,  # 2000 UZS
                "time": 1738051200000
            }
        }
        
        with patch('src.services.payments.verify_payme_signature', return_value=True):
            with patch('src.services.payments.process_payme_payment', return_value={"status": "paid"}):
                with patch('src.services.stars_api.buy_stars', return_value={"status": "success", "stars": 20.0}):
                    with patch('src.db.supabase_client.update_user_balance', return_value={"stars_balance": 120.0}):
                        webhook_response = client.post(
                            "/webhook/payme",
                            json=payme_webhook_data,
                            headers={"Content-Type": "application/json"}
                        )
                        
                        assert webhook_response.status_code == 200
        
        # Step 3: User enters contest with stars
        with patch('src.db.supabase_client.get_user_balance', return_value={"stars_balance": 120.0}):
            with patch('src.db.supabase_client.create_contest_entry', return_value={"entry_id": "entry_001", "status": "success"}):
                with patch('src.db.supabase_client.update_user_balance', return_value={"stars_balance": 110.0}):
                    contest_response = client.post(
                        "/api/contests/entry",
                        json={
                            "user_id": test_user_data["tg_id"],
                            "contest_id": test_contest_data["id"],
                            "payment_method": "stars",
                            "entry_price": test_contest_data["entry_price_stars"]
                        }
                    )
                    
                    assert contest_response.status_code == 200
                    entry_data = contest_response.json()
                    assert entry_data["status"] == "success"
                    assert "entry_id" in entry_data


class TestVIPPackageFlow:
    """Test VIP package and contest draw flow - UAT-02"""
    
    @pytest.mark.asyncio
    async def test_vip_package_with_draw(self, client: TestClient, test_user_data, test_contest_data):
        """Test VIP package purchase and contest draw - UAT-02"""
        
        # Step 1: User has sufficient stars balance
        with patch('src.db.supabase_client.get_user_balance', return_value={"stars_balance": 200.0}):
            
            # Step 2: User buys VIP package (100 stars for 10 extra tickets)
            with patch('src.db.supabase_client.create_contest_entry', return_value={"entry_id": "vip_entry_001", "status": "success"}):
                with patch('src.db.supabase_client.update_user_balance', return_value={"stars_balance": 100.0}):
                    vip_response = client.post(
                        "/api/contests/vip",
                        json={
                            "user_id": test_user_data["tg_id"],
                            "contest_id": test_contest_data["id"],
                            "vip_amount": 100.0  # 100 stars for VIP
                        }
                    )
                    
                    assert vip_response.status_code == 200
                    vip_data = vip_response.json()
                    assert vip_data["status"] == "success"
                    assert vip_data["extra_tickets"] == 10
        
        # Step 3: Contest draw process
        with patch('src.db.supabase_client.get_contest_entries', return_value={
            "entries": [
                {"id": "entry_001", "user_id": 123456789, "ticket_count": 1},
                {"id": "entry_002", "user_id": 987654321, "ticket_count": 11},  # VIP user
                {"id": "entry_003", "user_id": 111222333, "ticket_count": 1}
            ]
        }):
            with patch('src.services.contests.generate_proof_hash', return_value="proof_hash_12345"):
                with patch('src.db.supabase_client.select_winners', return_value={"winner_id": 987654321, "prize": "main_prize"}):
                    with patch('src.services.telegram.post_to_channel', return_value={"message_id": 12345, "status": "posted"}):
                        draw_response = client.post(
                            f"/api/contests/{test_contest_data['id']}/draw"
                        )
                        
                        assert draw_response.status_code == 200
                        draw_data = draw_response.json()
                        assert draw_data["status"] == "success"
                        assert "winners" in draw_data
                        assert "proof_hash" in draw_data


class TestReferralFlow:
    """Test referral flow - UAT-03"""
    
    @pytest.mark.asyncio
    async def test_referral_reward_flow(self, client: TestClient, test_user_data, test_referral_data):
        """Test referral reward flow - UAT-03"""
        
        referrer_id = test_referral_data["referrer_id"]
        referred_id = test_referral_data["referred_id"]
        
        # Step 1: New user joins with referral code
        with patch('src.db.supabase_client.get_user_by_referral_code', return_value={"user_id": referrer_id, "username": "referrer_user"}):
            with patch('src.db.supabase_client.create_user', return_value={"user_id": referred_id, "status": "created"}):
                with patch('src.db.supabase_client.create_referral', return_value={"referral_id": "ref_001", "status": "pending"}):
                    join_response = client.post(
                        "/api/users/join",
                        json={
                            "tg_id": referred_id,
                            "username": "new_user",
                            "referral_code": test_referral_data["referral_code"],
                            "first_name": "New",
                            "last_name": "User"
                        }
                    )
                    
                    assert join_response.status_code == 201
        
        # Step 2: Referred user makes first transaction
        with patch('src.services.stars_api.get_current_price', return_value=Decimal("100.0")):
            with patch('src.services.payments.create_payment', return_value={"payment_id": "ref_payment_001", "status": "pending"}):
                with patch('src.services.stars_api.buy_stars', return_value={"status": "success", "stars": 10.0}):
                    with patch('src.db.supabase_client.update_user_balance') as mock_update:
                        mock_update.side_effect = [
                            {"user_id": referred_id, "stars_balance": 10.0},  # Update referred user
                            {"user_id": referrer_id, "stars_balance": 150.0}  # Update referrer with reward
                        ]
                        
                        # First transaction by referred user
                        transaction_response = client.post(
                            "/api/stars/buy",
                            json={
                                "user_id": referred_id,
                                "amount_uzs": 1000.0,
                                "idempotency_key": "ref_transaction_001"
                            }
                        )
                        
                        assert transaction_response.status_code == 200
        
        # Step 3: Referral reward is processed
        with patch('src.db.supabase_client.update_referral_status', return_value={"status": "completed"}):
            reward_response = client.post(
                "/api/referrals/process_reward",
                json={
                    "referral_id": "ref_001",
                    "reward_amount": test_referral_data["reward_amount"]
                }
            )
            
            assert reward_response.status_code == 200
            reward_data = reward_response.json()
            assert reward_data["status"] == "success"


class TestAntifraudFlow:
    """Test antifraud flow - UAT-04"""
    
    @pytest.mark.asyncio
    async def test_antifraud_limit_exceeded(self, client: TestClient, test_user_data):
        """Test antifraud limit exceeded scenario - UAT-04"""
        
        # Step 1: User makes multiple transactions approaching daily limit
        daily_limit = Decimal("10000.0")
        current_usage = Decimal("9500.0")
        
        with patch('src.services.antifraud.get_daily_usage', return_value=current_usage):
            with patch('src.services.antifraud.check_daily_limit', return_value=False):  # Within limit
                
                # Transaction within limit
                response1 = client.post(
                    "/api/stars/buy",
                    json={
                        "user_id": test_user_data["tg_id"],
                        "amount_uzs": 400.0,  # Total would be 9900
                        "idempotency_key": "antifraud_001"
                    }
                )
                
                assert response1.status_code == 200
        
        # Step 2: User tries to exceed daily limit
        with patch('src.services.antifraud.get_daily_usage', return_value=Decimal("9800.0")):
            with patch('src.services.antifraud.check_daily_limit', return_value=True):  # Exceeds limit
                with patch('src.services.antifraud.block_user', return_value={"status": "blocked", "reason": "daily_limit_exceeded"}):
                    
                    response2 = client.post(
                        "/api/stars/buy",
                        json={
                            "user_id": test_user_data["tg_id"],
                            "amount_uzs": 300.0,  # Would exceed limit
                            "idempotency_key": "antifraud_002"
                        }
                    )
                    
                    assert response2.status_code == 429  # Too Many Requests
                    error_data = response2.json()
                    assert "error" in error_data
                    assert "limit" in error_data["error"].lower()
                    assert "blocked" in error_data["error"].lower() or "exceeded" in error_data["error"].lower()


class TestAdminSettingsFlow:
    """Test admin settings flow - UAT-05"""
    
    @pytest.mark.asyncio
    async def test_admin_spread_change_impact(self, client: TestClient, test_user_data):
        """Test admin spread change impact on calculations - UAT-05"""
        
        admin_user_id = 999999999  # Admin user
        
        # Step 1: Admin changes spread setting
        with patch('src.db.supabase_client.is_admin', return_value=True):
            with patch('src.db.supabase_client.update_setting', return_value={"status": "updated"}):
                spread_response = client.post(
                    "/api/admin/settings/spread",
                    json={
                        "user_id": admin_user_id,
                        "spread_percentage": 0.15  # Change from 12% to 15%
                    }
                )
                
                assert spread_response.status_code == 200
                spread_data = spread_response.json()
                assert spread_data["status"] == "success"
        
        # Step 2: Check impact on price calculations
        with patch('src.services.stars_api.get_current_price', return_value=Decimal("100.0")):
            with patch('src.config.settings.spread_default_pct', 0.15):  # New spread
                price_response = client.get("/api/prices/current")
                
                assert price_response.status_code == 200
                price_data = price_response.json()
                
                # Verify new spread is applied
                buy_price = Decimal(str(price_data["buy_price"]))
                sell_price = Decimal(str(price_data["sell_price"]))
                
                # With 15% spread: buy should be 115, sell should be 85
                expected_buy = Decimal("115.0")
                expected_sell = Decimal("85.0")
                
                assert buy_price == expected_buy
                assert sell_price == expected_sell
        
        # Step 3: User tries to buy with new prices
        with patch('src.services.payments.create_payment', return_value={"payment_id": "spread_test_001", "status": "pending"}):
            buy_response = client.post(
                "/api/stars/buy",
                json={
                    "user_id": test_user_data["tg_id"],
                    "amount_uzs": 1000.0,
                    "idempotency_key": "spread_test_001"
                }
            )
            
            assert buy_response.status_code == 200
            buy_data = buy_response.json()
            
            # Verify new price calculation is used
            assert "stars_amount" in buy_data
            # With 115 UZS per star, 1000 UZS should buy approximately 8.7 stars
            expected_stars = Decimal("1000") / Decimal("115")
            actual_stars = Decimal(str(buy_data["stars_amount"]))
            
            # Allow small rounding differences
            assert abs(actual_stars - expected_stars) < Decimal("0.1")


class TestMultiUserConcurrentFlow:
    """Test multi-user concurrent operations."""
    
    @pytest.mark.asyncio
    async def test_concurrent_user_operations(self, client: TestClient):
        """Test concurrent operations by multiple users."""
        
        user1_id = 111111111
        user2_id = 222222222
        
        # Simulate concurrent buy operations
        with patch('src.services.stars_api.get_current_price', return_value=Decimal("100.0")):
            with patch('src.services.payments.create_payment') as mock_payment:
                mock_payment.side_effect = [
                    {"payment_id": "concurrent_001", "status": "pending"},
                    {"payment_id": "concurrent_002", "status": "pending"}
                ]
                
                # User 1 buys
                response1 = client.post(
                    "/api/stars/buy",
                    json={
                        "user_id": user1_id,
                        "amount_uzs": 1000.0,
                        "idempotency_key": "concurrent_user1"
                    }
                )
                
                # User 2 buys simultaneously
                response2 = client.post(
                    "/api/stars/buy",
                    json={
                        "user_id": user2_id,
                        "amount_uzs": 1500.0,
                        "idempotency_key": "concurrent_user2"
                    }
                )
                
                assert response1.status_code == 200
                assert response2.status_code == 200
                
                # Both operations should succeed
                assert mock_payment.call_count == 2


class TestErrorRecoveryFlow:
    """Test error recovery scenarios."""
    
    @pytest.mark.asyncio
    async def test_payment_failure_recovery(self, client: TestClient, test_user_data):
        """Test payment failure and recovery flow."""
        
        # Step 1: Payment fails initially
        with patch('src.services.stars_api.get_current_price', return_value=Decimal("100.0")):
            with patch('src.services.payments.create_payment', side_effect=Exception("Payment service unavailable")):
                response = client.post(
                    "/api/stars/buy",
                    json={
                        "user_id": test_user_data["tg_id"],
                        "amount_uzs": 1000.0,
                        "idempotency_key": "recovery_test_001"
                    }
                )
                
                assert response.status_code == 500
        
        # Step 2: Retry succeeds
        with patch('src.services.payments.create_payment', return_value={"payment_id": "recovery_001", "status": "pending"}):
            retry_response = client.post(
                "/api/stars/buy",
                json={
                    "user_id": test_user_data["tg_id"],
                    "amount_uzs": 1000.0,
                    "idempotency_key": "recovery_test_002"  # Different key for retry
                }
            )
            
            assert retry_response.status_code == 200
