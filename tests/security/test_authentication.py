"""
Security tests for authentication and authorization
"""
import pytest
import hashlib
import hmac
import json
from unittest.mock import patch
from fastapi.testclient import TestClient


class TestWebhookSignatureValidation:
    """Test webhook signature validation."""
    
    def test_payme_signature_validation_valid(self, client: TestClient):
        """Test valid Payme signature validation."""
        payload = json.dumps({
            "id": "test_001",
            "method": "receipts.pay",
            "params": {
                "id": "test_001",
                "account": {"order_id": "order_001"},
                "amount": 100000,
                "time": 1738051200000
            }
        })
        
        secret_key = "test_secret_key"
        signature = hmac.new(
            secret_key.encode('utf-8'),
            payload.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        with patch('src.services.payments.verify_payme_signature', return_value=True):
            response = client.post(
                "/webhook/payme",
                data=payload,
                headers={
                    "Content-Type": "application/json",
                    "X-Payme-Signature": signature
                }
            )
            
            assert response.status_code == 200
    
    def test_payme_signature_validation_invalid(self, client: TestClient):
        """Test invalid Payme signature validation."""
        payload = json.dumps({
            "id": "test_001",
            "method": "receipts.pay",
            "params": {
                "id": "test_001",
                "account": {"order_id": "order_001"},
                "amount": 100000,
                "time": 1738051200000
            }
        })
        
        invalid_signature = "invalid_signature_hash"
        
        with patch('src.services.payments.verify_payme_signature', return_value=False):
            response = client.post(
                "/webhook/payme",
                data=payload,
                headers={
                    "Content-Type": "application/json",
                    "X-Payme-Signature": invalid_signature
                }
            )
            
            assert response.status_code == 403
    
    def test_payme_signature_validation_missing(self, client: TestClient):
        """Test missing Payme signature validation."""
        payload = json.dumps({
            "id": "test_001",
            "method": "receipts.pay",
            "params": {
                "id": "test_001",
                "account": {"order_id": "order_001"},
                "amount": 100000,
                "time": 1738051200000
            }
        })
        
        response = client.post(
            "/webhook/payme",
            data=payload,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 403
    
    def test_click_signature_validation_valid(self, client: TestClient):
        """Test valid Click signature validation."""
        payload = json.dumps({
            "click_trans_id": "test_click_001",
            "service_id": "test_service",
            "merchant_trans_id": "order_001",
            "amount": 1000.0,
            "action": "1",
            "sign_time": "1738051200"
        })
        
        secret_key = "test_click_secret"
        signature = hmac.new(
            secret_key.encode('utf-8'),
            payload.encode('utf-8'),
            hashlib.md5
        ).hexdigest()
        
        with patch('src.services.payments.verify_click_signature', return_value=True):
            response = client.post(
                "/webhook/click",
                data=payload,
                headers={
                    "Content-Type": "application/json",
                    "X-Click-Signature": signature
                }
            )
            
            assert response.status_code == 200


class TestRLSPolicies:
    """Test Row Level Security policies."""
    
    def test_user_can_only_access_own_data(self, client: TestClient):
        """Test user can only access their own data - RLS-001"""
        user1_id = 123456789
        user2_id = 987654321
        
        with patch('src.db.supabase_client.get_user_balance') as mock_balance:
            # User 1 tries to access their own data
            mock_balance.return_value = {"stars_balance": 100.0}
            response1 = client.get(f"/api/users/{user1_id}/balance")
            assert response1.status_code == 200
            
            # User 1 tries to access User 2's data (should fail)
            mock_balance.side_effect = PermissionError("Access denied")
            response2 = client.get(f"/api/users/{user2_id}/balance")
            assert response2.status_code == 403
    
    def test_admin_can_access_all_data(self, client: TestClient):
        """Test admin can access all user data."""
        admin_id = 999999999
        user_id = 123456789
        
        with patch('src.db.supabase_client.is_admin', return_value=True):
            with patch('src.db.supabase_client.get_user_balance', return_value={"stars_balance": 100.0}):
                response = client.get(
                    f"/api/users/{user_id}/balance",
                    headers={"X-Admin-User-ID": str(admin_id)}
                )
                assert response.status_code == 200
    
    def test_non_admin_cannot_access_admin_endpoints(self, client: TestClient):
        """Test non-admin cannot access admin endpoints - AD-001"""
        user_id = 123456789
        
        with patch('src.db.supabase_client.is_admin', return_value=False):
            response = client.get(
                "/api/admin/stats",
                headers={"X-User-ID": str(user_id)}
            )
            assert response.status_code == 403
    
    def test_owner_has_full_access(self, client: TestClient):
        """Test owner has full system access."""
        owner_id = 111111111
        
        with patch('src.db.supabase_client.is_owner', return_value=True):
            with patch('src.db.supabase_client.get_system_stats', return_value={"total_users": 1000}):
                response = client.get(
                    "/api/admin/system/stats",
                    headers={"X-Owner-ID": str(owner_id)}
                )
                assert response.status_code == 200


class TestRateLimiting:
    """Test rate limiting security."""
    
    def test_bruteforce_protection(self, client: TestClient):
        """Test bruteforce protection."""
        # Simulate rapid requests from same IP
        blocked_requests = 0
        
        for i in range(100):
            response = client.post(
                "/api/auth/login",
                json={
                    "username": "testuser",
                    "password": "wrongpassword"
                },
                headers={"X-Forwarded-For": "192.168.1.100"}
            )
            
            if response.status_code == 429:
                blocked_requests += 1
        
        assert blocked_requests > 0, "Bruteforce protection not working"
    
    def test_different_ips_not_rate_limited(self, client: TestClient):
        """Test different IPs are not rate limited together."""
        successful_requests = 0
        
        for i in range(50):
            response = client.post(
                "/api/auth/login",
                json={
                    "username": "testuser",
                    "password": "testpassword"
                },
                headers={"X-Forwarded-For": f"192.168.1.{i}"}  # Different IPs
            )
            
            if response.status_code == 200:
                successful_requests += 1
        
        assert successful_requests > 0, "Legitimate requests being blocked"


class TestInputValidation:
    """Test input validation security."""
    
    def test_sql_injection_prevention(self, client: TestClient):
        """Test SQL injection prevention."""
        malicious_inputs = [
            "'; DROP TABLE users; --",
            "1' OR '1'='1",
            "admin'--",
            "'; INSERT INTO users VALUES ('hacker', 'password'); --"
        ]
        
        for malicious_input in malicious_inputs:
            response = client.post(
                "/api/users/search",
                json={"username": malicious_input}
            )
            
            # Should not crash or expose data
            assert response.status_code in [400, 404, 422]
            
            # Response should not contain sensitive data
            if response.status_code == 200:
                response_data = response.json()
                assert "password" not in str(response_data).lower()
                assert "drop" not in str(response_data).lower()
    
    def test_xss_prevention(self, client: TestClient):
        """Test XSS prevention."""
        xss_payloads = [
            "<script>alert('xss')</script>",
            "javascript:alert('xss')",
            "<img src=x onerror=alert('xss')>",
            "';alert('xss');//"
        ]
        
        for payload in xss_payloads:
            response = client.post(
                "/api/contests/create",
                json={
                    "title": payload,
                    "description": "Test contest"
                }
            )
            
            # Should not crash
            assert response.status_code in [400, 422, 201]
            
            # If successful, content should be sanitized
            if response.status_code == 201:
                response_data = response.json()
                assert "<script>" not in response_data.get("title", "")
                assert "javascript:" not in response_data.get("title", "")
    
    def test_input_size_limits(self, client: TestClient):
        """Test input size limits."""
        # Test oversized input
        large_input = "A" * 10000  # 10KB string
        
        response = client.post(
            "/api/contests/create",
            json={
                "title": large_input,
                "description": "Test contest"
            }
        )
        
        assert response.status_code == 400 or response.status_code == 422
    
    def test_file_upload_validation(self, client: TestClient):
        """Test file upload validation."""
        # Test malicious file upload
        malicious_file_content = b"<?php system($_GET['cmd']); ?>"
        
        response = client.post(
            "/api/contests/upload-banner",
            files={
                "banner": ("malicious.php", malicious_file_content, "application/octet-stream")
            }
        )
        
        # Should reject non-image files
        assert response.status_code == 400


class TestSecretsManagement:
    """Test secrets management security."""
    
    def test_secrets_not_in_logs(self, client: TestClient):
        """Test secrets are not exposed in logs."""
        with patch('src.utils.logger.audit_log') as mock_log:
            response = client.post(
                "/api/auth/login",
                json={
                    "username": "testuser",
                    "password": "secretpassword123"
                }
            )
            
            # Check that password is not in log calls
            log_calls = [call.args for call in mock_log.call_args_list]
            for call_args in log_calls:
                log_message = str(call_args)
                assert "secretpassword123" not in log_message
                assert "password" not in log_message.lower()
    
    def test_api_keys_masked_in_responses(self, client: TestClient):
        """Test API keys are masked in responses."""
        with patch('src.db.supabase_client.get_user_api_keys', return_value={
            "payme_key": "pk_test_1234567890abcdef",
            "click_key": "click_test_abcdef1234567890"
        }):
            response = client.get("/api/user/api-keys")
            
            if response.status_code == 200:
                response_data = response.json()
                # Keys should be masked
                for key_value in response_data.values():
                    if isinstance(key_value, str) and len(key_value) > 10:
                        assert key_value.endswith("***") or "***" in key_value
    
    def test_environment_variables_protected(self, client: TestClient):
        """Test environment variables are not exposed."""
        response = client.get("/api/debug/env")
        
        # Debug endpoint should not exist or should be protected
        assert response.status_code in [404, 403, 401]
        
        # If it exists and returns data, check for secrets
        if response.status_code == 200:
            response_data = response.json()
            sensitive_keys = ["secret", "key", "password", "token"]
            for key in response_data:
                assert not any(sensitive in key.lower() for sensitive in sensitive_keys)


class TestHTTPSecurity:
    """Test HTTP security headers and configurations."""
    
    def test_security_headers_present(self, client: TestClient):
        """Test security headers are present."""
        response = client.get("/healthz")
        
        # Check for important security headers
        headers = response.headers
        
        # These should be set by the application or reverse proxy
        security_headers = [
            "X-Content-Type-Options",
            "X-Frame-Options", 
            "X-XSS-Protection",
            "Strict-Transport-Security"
        ]
        
        # At least some security headers should be present
        present_headers = [header for header in security_headers if header in headers]
        assert len(present_headers) > 0, "No security headers found"
    
    def test_cors_configuration(self, client: TestClient):
        """Test CORS configuration."""
        response = client.options(
            "/api/prices/current",
            headers={
                "Origin": "https://malicious-site.com",
                "Access-Control-Request-Method": "POST"
            }
        )
        
        # CORS should be properly configured
        cors_headers = response.headers
        
        # Should either reject or properly configure CORS
        if "Access-Control-Allow-Origin" in cors_headers:
            allowed_origin = cors_headers["Access-Control-Allow-Origin"]
            # Should not allow all origins
            assert allowed_origin != "*"
            # Should not allow malicious origins
            assert "malicious-site.com" not in allowed_origin


class TestDataEncryption:
    """Test data encryption and protection."""
    
    def test_sensitive_data_encrypted(self, client: TestClient):
        """Test sensitive data is encrypted at rest."""
        with patch('src.db.supabase_client.get_user_data', return_value={
            "user_id": 123456789,
            "phone_number": "encrypted_phone_hash",
            "payment_cards": "encrypted_card_data"
        }):
            response = client.get("/api/users/123456789/profile")
            
            if response.status_code == 200:
                response_data = response.json()
                # Sensitive data should not be in plain text
                if "phone_number" in response_data:
                    assert response_data["phone_number"] != "+998901234567"
                if "payment_cards" in response_data:
                    assert "encrypted" in str(response_data["payment_cards"]).lower()
    
    def test_password_hashing(self, client: TestClient):
        """Test passwords are properly hashed."""
        with patch('src.db.supabase_client.create_user') as mock_create:
            response = client.post(
                "/api/users/register",
                json={
                    "username": "testuser",
                    "password": "plaintextpassword123",
                    "email": "test@example.com"
                }
            )
            
            if response.status_code == 201:
                # Check that password was hashed before storage
                call_args = mock_create.call_args
                stored_data = call_args[1] if call_args and len(call_args) > 1 else {}
                
                if "password" in stored_data:
                    stored_password = stored_data["password"]
                    assert stored_password != "plaintextpassword123"
                    assert len(stored_password) > 20  # Hashed passwords are longer
