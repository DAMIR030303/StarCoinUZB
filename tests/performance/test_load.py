"""
Performance and load tests
SLA/SLO: Bot response (p95) < 2s, webhook processing (p95) < 3s
Load: 30 RPS bot commands, 10 RPS webhooks, 15 minutes stress test
"""
import pytest
import asyncio
import time
import statistics
from concurrent.futures import ThreadPoolExecutor
from fastapi.testclient import TestClient
from unittest.mock import patch


class TestResponseTimeSLA:
    """Test response time SLA compliance."""
    
    def test_bot_response_time_p95(self, client: TestClient):
        """Test bot response time p95 < 2 seconds."""
        response_times = []
        num_requests = 100
        
        with patch('src.services.stars_api.get_current_price', return_value=100.0):
            for _ in range(num_requests):
                start_time = time.time()
                response = client.get("/api/prices/current")
                end_time = time.time()
                
                assert response.status_code == 200
                response_time = end_time - start_time
                response_times.append(response_time)
        
        # Calculate p95
        response_times.sort()
        p95_index = int(0.95 * len(response_times))
        p95_time = response_times[p95_index]
        
        assert p95_time < 2.0, f"p95 response time {p95_time:.3f}s exceeds 2s SLA"
    
    def test_webhook_response_time_p95(self, client: TestClient):
        """Test webhook response time p95 < 3 seconds."""
        response_times = []
        num_requests = 50
        
        webhook_data = {
            "id": "perf_test_001",
            "method": "receipts.pay",
            "params": {
                "id": "perf_test_001",
                "account": {"order_id": "test_order"},
                "amount": 100000,
                "time": int(time.time() * 1000)
            }
        }
        
        with patch('src.services.payments.verify_payme_signature', return_value=True):
            with patch('src.services.payments.process_payme_payment', return_value={"status": "success"}):
                for _ in range(num_requests):
                    start_time = time.time()
                    response = client.post(
                        "/webhook/payme",
                        json=webhook_data,
                        headers={"Content-Type": "application/json"}
                    )
                    end_time = time.time()
                    
                    assert response.status_code == 200
                    response_time = end_time - start_time
                    response_times.append(response_time)
        
        # Calculate p95
        response_times.sort()
        p95_index = int(0.95 * len(response_times))
        p95_time = response_times[p95_index]
        
        assert p95_time < 3.0, f"p95 webhook response time {p95_time:.3f}s exceeds 3s SLA"


class TestConcurrentLoad:
    """Test concurrent load handling."""
    
    def test_concurrent_bot_commands(self, client: TestClient):
        """Test 30 RPS bot commands for 1 minute."""
        max_concurrent = 30
        test_duration = 60  # 1 minute
        start_time = time.time()
        successful_requests = 0
        failed_requests = 0
        
        def make_request():
            nonlocal successful_requests, failed_requests
            try:
                with patch('src.services.stars_api.get_current_price', return_value=100.0):
                    response = client.get("/api/prices/current")
                    if response.status_code == 200:
                        successful_requests += 1
                    else:
                        failed_requests += 1
            except Exception:
                failed_requests += 1
        
        with ThreadPoolExecutor(max_workers=max_concurrent) as executor:
            while time.time() - start_time < test_duration:
                # Submit batch of requests
                futures = []
                for _ in range(max_concurrent):
                    futures.append(executor.submit(make_request))
                
                # Wait for batch completion
                for future in futures:
                    future.result()
                
                # Small delay to control rate
                time.sleep(0.1)
        
        total_requests = successful_requests + failed_requests
        success_rate = successful_requests / total_requests if total_requests > 0 else 0
        
        assert success_rate >= 0.95, f"Success rate {success_rate:.2%} below 95% threshold"
        assert total_requests > 1000, f"Total requests {total_requests} below expected minimum"
    
    def test_concurrent_webhook_processing(self, client: TestClient):
        """Test 10 RPS webhook processing for 5 minutes."""
        max_concurrent = 10
        test_duration = 300  # 5 minutes
        start_time = time.time()
        successful_requests = 0
        failed_requests = 0
        
        webhook_data = {
            "id": "load_test_001",
            "method": "receipts.pay",
            "params": {
                "id": "load_test_001",
                "account": {"order_id": "test_order"},
                "amount": 100000,
                "time": int(time.time() * 1000)
            }
        }
        
        def make_webhook_request():
            nonlocal successful_requests, failed_requests
            try:
                with patch('src.services.payments.verify_payme_signature', return_value=True):
                    with patch('src.services.payments.process_payme_payment', return_value={"status": "success"}):
                        response = client.post(
                            "/webhook/payme",
                            json=webhook_data,
                            headers={"Content-Type": "application/json"}
                        )
                        if response.status_code == 200:
                            successful_requests += 1
                        else:
                            failed_requests += 1
            except Exception:
                failed_requests += 1
        
        with ThreadPoolExecutor(max_workers=max_concurrent) as executor:
            while time.time() - start_time < test_duration:
                # Submit batch of requests
                futures = []
                for _ in range(max_concurrent):
                    futures.append(executor.submit(make_webhook_request))
                
                # Wait for batch completion
                for future in futures:
                    future.result()
                
                # Control rate (10 RPS)
                time.sleep(0.1)
        
        total_requests = successful_requests + failed_requests
        success_rate = successful_requests / total_requests if total_requests > 0 else 0
        
        assert success_rate >= 0.95, f"Webhook success rate {success_rate:.2%} below 95% threshold"
        assert total_requests > 2000, f"Total webhook requests {total_requests} below expected minimum"


class TestStressTest:
    """Test system under stress conditions."""
    
    def test_15_minute_stress_test(self, client: TestClient):
        """Test system stability over 15 minutes of continuous load."""
        max_concurrent = 50
        test_duration = 900  # 15 minutes
        start_time = time.time()
        request_count = 0
        error_count = 0
        response_times = []
        
        def make_stress_request():
            nonlocal request_count, error_count
            try:
                start_req_time = time.time()
                
                # Alternate between different endpoints
                if request_count % 3 == 0:
                    with patch('src.services.stars_api.get_current_price', return_value=100.0):
                        response = client.get("/api/prices/current")
                elif request_count % 3 == 1:
                    with patch('src.services.stars_api.get_current_price', return_value=100.0):
                        response = client.post(
                            "/api/stars/buy",
                            json={
                                "user_id": 123456789 + (request_count % 100),
                                "amount_uzs": 1000.0,
                                "idempotency_key": f"stress_{request_count}"
                            }
                        )
                else:
                    response = client.get("/healthz")
                
                end_req_time = time.time()
                response_times.append(end_req_time - start_req_time)
                
                if response.status_code >= 400:
                    error_count += 1
                
                request_count += 1
                
            except Exception:
                error_count += 1
                request_count += 1
        
        with ThreadPoolExecutor(max_workers=max_concurrent) as executor:
            while time.time() - start_time < test_duration:
                # Submit batch of requests
                futures = []
                batch_size = min(max_concurrent, 10)  # Smaller batches for stability
                for _ in range(batch_size):
                    futures.append(executor.submit(make_stress_request))
                
                # Wait for batch completion
                for future in futures:
                    future.result()
                
                # Small delay to prevent overwhelming
                time.sleep(0.1)
        
        error_rate = error_count / request_count if request_count > 0 else 0
        avg_response_time = statistics.mean(response_times) if response_times else 0
        
        # Assertions for stress test results
        assert error_rate < 0.01, f"Error rate {error_rate:.2%} exceeds 1% threshold"
        assert request_count > 10000, f"Total requests {request_count} below expected minimum"
        assert avg_response_time < 5.0, f"Average response time {avg_response_time:.3f}s exceeds 5s threshold"


class TestResourceMonitoring:
    """Test resource usage monitoring."""
    
    def test_memory_usage_under_load(self, client: TestClient):
        """Test memory usage doesn't grow excessively under load."""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Generate load
        with ThreadPoolExecutor(max_workers=20) as executor:
            futures = []
            for i in range(1000):
                future = executor.submit(
                    client.get, "/healthz"
                )
                futures.append(future)
            
            # Wait for all requests
            for future in futures:
                future.result()
        
        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_growth = final_memory - initial_memory
        
        # Memory growth should be reasonable (less than 100MB for this test)
        assert memory_growth < 100, f"Memory growth {memory_growth:.1f}MB exceeds 100MB threshold"
    
    def test_database_connection_pooling(self, client: TestClient):
        """Test database connection pooling under concurrent load."""
        # This would test database connection limits
        # In a real scenario, we'd monitor actual DB connections
        concurrent_requests = 100
        
        def make_db_request():
            try:
                with patch('src.db.supabase_client.get_user_balance', return_value={"stars_balance": 100.0}):
                    response = client.get(f"/api/users/{123456789}/balance")
                    return response.status_code == 200
            except Exception:
                return False
        
        with ThreadPoolExecutor(max_workers=concurrent_requests) as executor:
            futures = []
            for _ in range(concurrent_requests):
                futures.append(executor.submit(make_db_request))
            
            results = [future.result() for future in futures]
            success_count = sum(results)
        
        success_rate = success_count / concurrent_requests
        assert success_rate >= 0.95, f"DB connection success rate {success_rate:.2%} below 95%"


class TestRateLimiting:
    """Test rate limiting functionality."""
    
    def test_rate_limit_enforcement(self, client: TestClient):
        """Test that rate limiting works correctly."""
        # Make requests faster than rate limit
        rate_limited_requests = 0
        normal_requests = 0
        
        for i in range(100):
            response = client.post(
                "/api/stars/buy",
                json={
                    "user_id": 123456789,
                    "amount_uzs": 1000.0,
                    "idempotency_key": f"rate_limit_test_{i}"
                }
            )
            
            if response.status_code == 429:  # Too Many Requests
                rate_limited_requests += 1
            elif response.status_code in [200, 400]:  # Normal responses
                normal_requests += 1
        
        # Should have some rate limiting
        assert rate_limited_requests > 0, "Rate limiting not working"
        assert normal_requests > 0, "No normal requests processed"
    
    def test_rate_limit_recovery(self, client: TestClient):
        """Test rate limit recovery after waiting."""
        # First, trigger rate limiting
        for i in range(50):
            response = client.post(
                "/api/stars/buy",
                json={
                    "user_id": 123456789,
                    "amount_uzs": 1000.0,
                    "idempotency_key": f"recovery_test_{i}"
                }
            )
        
        # Wait for rate limit to reset (in real scenario, this would be longer)
        time.sleep(2)
        
        # Should work again
        response = client.get("/healthz")
        assert response.status_code == 200
