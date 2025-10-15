# from locust import HttpUser, task, between
# import json, random, string, time

# class AmbakLoginUser(HttpUser):
#     host = "https://api.stage.a-ambak.in"
#     wait_time = between(1, 3)

#     # API Endpoints
#     LOGIN_URL = "/api/auth/login"
#     VERIFY_OTP_URL = "/api/auth/verify-otp"
#     PROFILE_URL = "/api/auth/profile"
#     CREATE_ADMIN_URL = "/api/super_admin/create-admin"

#     def on_start(self):
#         """Run once per simulated user — login and store token."""
#         self.token = None
#         print("\n🔹 Starting new user session...")
#         self.login_and_get_token()

#     # ----------------------------
#     # 🔹 Utility methods for dynamic data
#     # ----------------------------
#     def generate_fullname(self):
#         first_names = ["Ain", "Beta", "Cyber", "Hydro", "Mukul", "Zen", "Nova", "Echo"]
#         last_names = ["Admin", "Tester", "Manager", "Builder", "Chief", "Creator"]
#         return f"{random.choice(first_names)} {random.choice(last_names)}"

#     def generate_email(self):
#         timestamp = str(int(time.time() * 1000))
#         random_char = random.choice(string.ascii_lowercase)
#         return f"user{timestamp}{random_char}@yopmail.com"

#     def generate_mobile(self):
#         start_digit = random.choice(["9", "8", "7", "6"])
#         remaining = ''.join(random.choices(string.digits, k=9))
#         return start_digit + remaining

#     # ----------------------------
#     # 🔹 Authentication Flow (run once)
#     # ----------------------------
#     def login_and_get_token(self):
#         # Step 1: Login
#         login_payload = {
#             "role": "SUPER_ADMIN",
#             "username": "lt_certin_superadmin@yopmail.com",
#             "password": "Secret@123"
#         }

#         with self.client.post(self.LOGIN_URL, json=login_payload, catch_response=True) as response:
#             if response.status_code != 200:
#                 response.failure(f"❌ Login failed ({response.status_code}) {response.text}")
#                 return
#             res_json = response.json()
#             if not res_json.get("success"):
#                 response.failure(f"❌ Login unsuccessful: {res_json.get('message')}")
#                 return
#             print(f"✅ Login successful. User ID: {res_json['data']['userId']}")
#             response.success()

#         # Step 2: Verify OTP
#         otp_payload = {
#             "email": "lt_certin_superadmin@yopmail.com",
#             "emailOtp": "123456"
#         }

#         with self.client.post(self.VERIFY_OTP_URL, json=otp_payload, catch_response=True) as response:
#             if response.status_code != 200:
#                 response.failure(f"❌ OTP API failed ({response.status_code}) {response.text}")
#                 return
#             res_json = response.json()
#             if not res_json.get("success"):
#                 response.failure(f"❌ OTP verification failed: {res_json.get('message')}")
#                 return
#             self.token = res_json["data"]["token"]
#             print("✅ OTP verified successfully.")
#             response.success()

#         # Step 3: Get Profile
#         headers = {"Authorization": f"Bearer {self.token}"}
#         with self.client.get(self.PROFILE_URL, headers=headers, catch_response=True) as response:
#             if response.status_code != 200:
#                 response.failure(f"❌ Profile API failed ({response.status_code}) {response.text}")
#                 return
#             res_json = response.json()
#             if not res_json.get("success"):
#                 response.failure(f"❌ Profile fetch failed: {res_json.get('message')}")
#                 return
#             print("✅ Profile fetched successfully.")
#             response.success()

#     # ----------------------------
#     # 🔹 Repeated Task: Create Admin
#     # ----------------------------
#     @task
#     def create_admin(self):
#         if not self.token:
#             print("⚠️ No valid token, skipping admin creation.")
#             return

#         headers = {
#             "Authorization": f"Bearer {self.token}",
#             "Content-Type": "application/json"
#         }

#         admin_payload = {
#             "fullname": self.generate_fullname(),
#             "email": self.generate_email(),
#             "mobile": self.generate_mobile(),
#             "role": "admin"
#         }

#         print("\n🔹 Creating Admin with payload:", json.dumps(admin_payload))
#         with self.client.post(self.CREATE_ADMIN_URL, json=admin_payload, headers=headers, catch_response=True) as response:
#             if response.status_code == 200:
#                 try:
#                     res_json = response.json()
#                     if res_json.get("success"):
#                         print(f"✅ Admin created successfully: {admin_payload['email']}")
#                         response.success()
#                     else:
#                         response.failure(f"❌ Admin creation failed: {res_json.get('message')}")
#                 except Exception as e:
#                     response.failure(f"❌ JSON parse error in create-admin: {e}")
#             else:
#                 print(f"❌ Create-admin API failed ({response.status_code}) {response.text}")
#                 response.failure(f"❌ Create-admin API failed ({response.status_code}) {response.text}")

from locust import HttpUser, task, between
import json, random, string, time


class AmbakLoginUser(HttpUser):
    host = "https://api.stage.a-ambak.in"
    wait_time = between(1, 3)

    # API Endpoints
    LOGIN_URL = "/api/auth/login"
    VERIFY_OTP_URL = "/api/auth/verify-otp"
    PROFILE_URL = "/api/auth/profile"
    CREATE_ADMIN_URL = "/api/super_admin/create-admin"

    def on_start(self):
        """Run once per simulated user — login and store token & csrfToken."""
        self.token = None
        self.csrf_token = None
        print("\n🔹 Starting new user session...")
        self.login_and_get_token()

    # ----------------------------
    # 🔹 Utility methods for dynamic data
    # ----------------------------
    def generate_fullname(self):
        first_names = ["Ain", "Beta", "Cyber", "Hydro", "Mukul", "Zen", "Nova", "Echo"]
        last_names = ["Admin", "Tester", "Manager", "Builder", "Chief", "Creator"]
        return f"{random.choice(first_names)} {random.choice(last_names)}"

    def generate_email(self):
        timestamp = str(int(time.time() * 1000))
        random_char = random.choice(string.ascii_lowercase)
        return f"user{timestamp}{random_char}@yopmail.com"

    def generate_mobile(self):
        start_digit = random.choice(["9", "8", "7", "6"])
        remaining = ''.join(random.choices(string.digits, k=9))
        return start_digit + remaining

    # ----------------------------
    # 🔹 Authentication Flow (run once)
    # ----------------------------
    def login_and_get_token(self):
        # Step 1: Login
        login_payload = {
            "role": "SUPER_ADMIN",
            "username": "lt_certin_superadmin@yopmail.com",
            "password": "Secret@123"
        }

        with self.client.post(self.LOGIN_URL, json=login_payload, catch_response=True) as response:
            if response.status_code != 200:
                response.failure(f"❌ Login failed ({response.status_code}) {response.text}")
                return
            res_json = response.json()
            if not res_json.get("success"):
                response.failure(f"❌ Login unsuccessful: {res_json.get('message')}")
                return
            print(f"✅ Login successful. User ID: {res_json['data']['userId']}")
            response.success()

        # Step 2: Verify OTP
        otp_payload = {
            "email": "lt_certin_superadmin@yopmail.com",
            "emailOtp": "123456"
        }

        with self.client.post(self.VERIFY_OTP_URL, json=otp_payload, catch_response=True) as response:
            res_json = response.json()
            if response.status_code != 200 or not res_json.get("success"):
                response.failure(f"❌ OTP verification failed ({response.status_code}): {res_json.get('message')}")
                return

            # Store token and csrfToken for future API calls
            self.token = res_json["data"]["token"]
            self.csrf_token = res_json["data"]["csrfToken"]
            print("✅ OTP verified successfully. Token & csrfToken stored.")
            response.success()

        # Step 3: Get Profile
        headers = {"Authorization": f"Bearer {self.token}", "csrf-token": self.csrf_token}
        with self.client.get(self.PROFILE_URL, headers=headers, catch_response=True) as response:
            res_json = response.json()
            if response.status_code != 200 or not res_json.get("success"):
                response.failure(f"❌ Profile fetch failed ({response.status_code}): {res_json.get('message')}")
                return
            print("✅ Profile fetched successfully.")
            response.success()

    # ----------------------------
    # 🔹 Repeated Task: Create Admin
    # ----------------------------
    @task
    def create_admin(self):
        if not self.token or not self.csrf_token:
            print("⚠️ No valid token or csrf-token, skipping admin creation.")
            return

        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
            "csrf-token": self.csrf_token  # Include csrf-token in header
        }

        admin_payload = {
            "fullname": self.generate_fullname(),
            "email": self.generate_email(),
            "mobile": self.generate_mobile(),
            "role": "admin"
        }

        print("\n🔹 Creating Admin with payload:", json.dumps(admin_payload))
        with self.client.post(self.CREATE_ADMIN_URL, json=admin_payload, headers=headers, catch_response=True) as response:
            if response.status_code == 200:
                try:
                    res_json = response.json()
                    if res_json.get("success"):
                        print(f"✅ Admin created successfully: {admin_payload['email']}")
                        response.success()
                    else:
                        response.failure(f"❌ Admin creation failed: {res_json.get('message')}")
                except Exception as e:
                    response.failure(f"❌ JSON parse error in create-admin: {e}")
            else:
                response.failure(f"❌ Create-admin API failed ({response.status_code}): {response.text}")



