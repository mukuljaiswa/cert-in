from locust import task, TaskSet
from utils import read_csv, get_cyclic_user, generate_fullname, generate_email, generate_mobile
import random
import string
import time

class AdminTasks(TaskSet):
    """Admin tasks as a TaskSet that can be used in any HttpUser"""
    
    # URLs
    LOGIN_URL = "/api/auth/login"
    VERIFY_OTP_URL = "/api/auth/verify-otp"
    PROFILE_URL = "/api/auth/profile"
    GRAPH = "/api/admin/graph"
    DASHBOARD = "/api/admin/dashboard"
    NOTIFICATIONS = "/api/admin/notifications"
    CREATE_ORG = "/api/admin/create-organisation"
    LIST_ORG = "/api/admin/list-organisations"
    UPDATE_PROFILE = "/api/admin/update-profile-request/b1090ce2-81b6-4180-b178-754b04de8ac3"
    AUDIT_TRAIL = "/api/admin/audit-trail-list"
    ACTIVITY_LOGS = "/api/admin/activity-logs"

    def on_start(self):
        """Run when the TaskSet starts"""
        # Initialize user credentials
        if not hasattr(self.parent, 'admin_users'):
            # Load admin users once per HttpUser instance
            self.parent.admin_users = read_csv("users_data/admin.csv")
            self.parent.admin_user_index = 0
        
        self.parent.admin_user_index += 1
        self.cred = get_cyclic_user(self.parent.admin_users, self.parent.admin_user_index)
        self.token = None
        self.csrf_token = None
        self.user_id = None
        self.login_and_verify_otp()

    def generate_org_name(self):
        """Generate unique organization name"""
        timestamp = str(int(time.time() * 1000))[-6:]  # Last 6 digits of timestamp
        random_chars = ''.join(random.choices(string.ascii_lowercase, k=4))
        return f"org{timestamp}{random_chars}"

    def generate_org_number(self):
        """Generate unique organization number"""
        timestamp = str(int(time.time() * 1000))[-6:]  # Last 6 digits of timestamp
        random_digits = ''.join(random.choices(string.digits, k=4))
        return f"org{timestamp}{random_digits}"

    def generate_random_name(self):
        """Generate 8-digit random name"""
        # Generate 8 random lowercase letters
        random_name = ''.join(random.choices(string.ascii_lowercase, k=8))
        return random_name

    def login_and_verify_otp(self):
        """Complete login flow: login → verify OTP → get tokens"""
        # Step 1: Login to get userId
        payload = {
            "role": "ADMIN",
            "username": self.cred["email"],
            "password": "Secret@123"
        }
        print("🔧 Step 1: Login with payload:", payload)
        
        with self.client.post(self.LOGIN_URL, json=payload, catch_response=True, name="admin_login") as resp:
            if resp.status_code == 200:
                try:
                    response_json = resp.json()
                    print("🔧 Login response:", response_json)
                    
                    if "data" in response_json and "userId" in response_json["data"]:
                        self.user_id = response_json["data"]["userId"]
                        print(f"✅ Login successful. User ID: {self.user_id}")
                        resp.success()
                    else:
                        print(f"❌ UserId not found in response")
                        resp.failure("UserId not found in response")
                        return
                        
                except Exception as e:
                    print(f"❌ JSON parsing error: {e}")
                    resp.failure(f"JSON parsing error: {e}")
                    return
            else:
                print(f"❌ Login failed with status {resp.status_code}")
                resp.failure(f"Login failed: {resp.status_code}")
                return

        # Step 2: Verify OTP - this returns both token and csrfToken
        print("🔧 Step 2: Verifying OTP...")
        otp_payload = {
            "email": self.cred["email"], 
            "emailOtp": "123456",
            "userId": self.user_id  # Include userId if required
        }
        
        with self.client.post(self.VERIFY_OTP_URL, json=otp_payload, catch_response=True, name="verify_otp") as resp:
            if resp.status_code == 200:
                try:
                    response_json = resp.json()
                    print("🔧 OTP verification response received")
                    
                    # Extract both tokens
                    if "data" in response_json:
                        data = response_json["data"]
                        if "token" in data:
                            self.token = data["token"]
                            print(f"✅ JWT Token: {self.token[:50]}...")
                        if "csrfToken" in data:
                            self.csrf_token = data["csrfToken"]
                            print(f"✅ CSRF Token: {self.csrf_token}")
                        
                    if not self.token:
                        print(f"❌ Token not found in OTP response")
                        resp.failure("Token not found in OTP response")
                        return
                    
                    if not self.csrf_token:
                        print(f"⚠️ CSRF Token not found in OTP response")
                    
                    resp.success()
                    
                except Exception as e:
                    print(f"❌ OTP response JSON error: {e}")
                    resp.failure(f"OTP response JSON error: {e}")
                    return
            else:
                print(f"❌ OTP verification failed: {resp.status_code} - {resp.text}")
                resp.failure(f"OTP verification failed: {resp.status_code}")
                return

        # Step 3: Make initial API calls with both tokens
        if self.token:
            print("🔧 Step 3: Making initial API calls with tokens...")
            headers = self.get_headers()
            
            # Call once per session APIs
            self.client.get(self.PROFILE_URL, headers=headers, name="get_profile")
            self.client.get(self.GRAPH, headers=headers, name="get_graph")
            self.client.get(self.DASHBOARD, headers=headers, name="get_dashboard")
            self.client.get(self.NOTIFICATIONS, headers=headers, name="get_notifications")
            print("✅ Initial setup completed")
        else:
            print("❌ No token available after OTP verification")

    def get_headers(self):
        """Get headers with both Authorization and CSRF tokens"""
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
        
        # Add CSRF token if available
        if self.csrf_token:
            headers["csrf-token"] = self.csrf_token
            # Also try common CSRF header names
            headers["X-CSRF-Token"] = self.csrf_token
            headers["X-XSRF-TOKEN"] = self.csrf_token
        
        return headers

    @task
    def admin_workflow(self):
        """Main admin workflow task"""
        if not self.token:
            print("❌ No JWT token available, skipping admin tasks")
            return

        headers = self.get_headers()
        
        print("🔧 Starting admin workflow...")
        
        # Create organization with unique data
        org_payload = {
            "email": generate_email(),
            "mobile": generate_mobile(),
            "org_name": self.generate_org_name(),
            "org_number": self.generate_org_number(),
            "role": "AUDITING_ORG"
        }
        
        print(f"🔧 Creating organization with payload: {org_payload}")
        
        with self.client.post(self.CREATE_ORG, json=org_payload, 
                            headers=headers, catch_response=True, name="create_organisation") as resp:
            if resp.status_code in [200, 201]:
                try:
                    response_json = resp.json()
                    if response_json.get("success"):
                        print(f"✅ Organization created successfully: {org_payload['org_name']}")
                        resp.success()
                    else:
                        print(f"❌ Organization creation failed in response: {response_json}")
                        resp.failure(f"Organization creation failed: {response_json.get('message', 'Unknown error')}")
                except Exception as e:
                    print(f"❌ JSON parsing error: {e}")
                    resp.failure(f"JSON parsing error: {e}")
            else:
                print(f"❌ Create org failed: {resp.status_code} - {resp.text}")
                resp.failure(f"Create org failed: {resp.status_code}")

        # Update profile with dynamic data
        update_profile_payload = {
            "name": self.generate_random_name(),
            "email": generate_email(),
            "mobile": generate_mobile(),
            "org_number": self.generate_org_number()
        }
        
        print(f"🔧 Updating profile with payload: {update_profile_payload}")
        
        with self.client.patch(self.UPDATE_PROFILE, json=update_profile_payload, 
                             headers=headers, catch_response=True, name="update_profile") as resp:
            if resp.status_code == 200:
                try:
                    response_json = resp.json()
                    if response_json.get("success"):
                        print(f"✅ Profile updated successfully: {update_profile_payload['name']}")
                        resp.success()
                    else:
                        print(f"❌ Profile update failed in response: {response_json}")
                        resp.failure(f"Profile update failed: {response_json.get('message', 'Unknown error')}")
                except Exception as e:
                    print(f"❌ JSON parsing error: {e}")
                    resp.failure(f"JSON parsing error: {e}")
            else:
                print(f"❌ Update profile failed: {resp.status_code} - {resp.text}")
                resp.failure(f"Update profile failed: {resp.status_code}")

        # Other admin tasks with proper error handling
        with self.client.get(self.LIST_ORG, headers=headers, catch_response=True, name="list_organisations") as resp:
            if resp.status_code == 200:
                resp.success()
            else:
                resp.failure(f"List org failed: {resp.status_code}")

        with self.client.get(self.AUDIT_TRAIL, headers=headers, catch_response=True, name="audit_trail") as resp:
            if resp.status_code == 200:
                resp.success()
            else:
                resp.failure(f"Audit trail failed: {resp.status_code}")

        with self.client.get(self.ACTIVITY_LOGS, headers=headers, catch_response=True, name="activity_logs") as resp:
            if resp.status_code == 200:
                resp.success()
            else:
                resp.failure(f"Activity logs failed: {resp.status_code}")

        with self.client.get(self.PROFILE_URL, headers=headers, catch_response=True, name="get_profile_again") as resp:
            if resp.status_code == 200:
                resp.success()
            else:
                resp.failure(f"Get profile failed: {resp.status_code}")
        
        print("✅ Admin workflow completed")

    def on_stop(self):
        """Run when the TaskSet stops"""
        print("🛑 AdminTasks stopping")