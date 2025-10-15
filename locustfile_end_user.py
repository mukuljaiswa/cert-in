from locust import task, TaskSet
import json

class EndUserTasks(TaskSet):
    CSRF_URL = "/api/user/token"
    AUDIT_DETAIL_URL = "/api/user/audit-detail"

    @task
    def get_token_and_audit_detail(self):
        """Single task that gets token and then uses it for audit detail"""
        self.audit_number = "AUD202510239433"
        
        # Step 1: Get CSRF token
        with self.client.get(self.CSRF_URL, catch_response=True, name="01_get_csrf_token") as response:
            if response.status_code == 200:
                try:
                    res_json = response.json()
                    csrf_token = res_json.get("data")  # Token is in 'data' field
                    if not csrf_token:
                        response.failure("❌ CSRF token missing in response")
                        return  # Stop if no token
                    
                    print(f"✅ CSRF token fetched: {csrf_token}")
                    response.success()
                    
                    # Step 2: Immediately use the token for audit detail
                    headers = {
                        "csrf-token": csrf_token,
                        "Content-Type": "application/json"
                    }
                    payload = {"audit_number": self.audit_number}
                    
                    with self.client.post(
                        self.AUDIT_DETAIL_URL, 
                        json=payload, 
                        headers=headers, 
                        catch_response=True,
                        name="02_audit_detail"
                    ) as audit_response:
                        if audit_response.status_code == 200:
                            print(f"✅ Audit detail successful for {self.audit_number}")
                            audit_response.success()
                        else:
                            print(f"❌ Audit detail failed: {audit_response.text}")
                            audit_response.failure(f"Status: {audit_response.status_code}")
                            
                except Exception as e:
                    response.failure(f"❌ JSON parse error: {e}")
            else:
                response.failure(f"❌ CSRF token API failed ({response.status_code})")