from locust import HttpUser, task, between
import json, random, string, time, requests


class AmbakLoginUser(HttpUser):
    """
    Locust load test class that uses ONE shared Super Admin login session
    (token + CSRF + cookies) across all user threads.
    """

    host = "https://api.stage.a-ambak.in"
    wait_time = between(1, 3)

    # Class-level shared variables (shared across all threads)
    shared_initialized = False
    shared_token = None
    shared_csrf = None
    shared_cookies = None

    # API Endpoints
    LOGIN_URL = "/api/auth/login"
    VERIFY_OTP_URL = "/api/auth/verify-otp"
    PROFILE_URL = "/api/auth/profile"
    CREATE_ADMIN_URL = "/api/super_admin/create-admin"

    def on_start(self):
        """
        Runs at the start of each user thread.
        Only the FIRST thread logs in and stores the shared tokens & cookies.
        All other threads reuse them.
        """
        if not AmbakLoginUser.shared_initialized:
            print("\n🔹 [INIT] Logging in as SUPER_ADMIN once...")
            self.initialize_shared_session()
            AmbakLoginUser.shared_initialized = True
        else:
            print("🔹 [INFO] Using existing shared token & cookies for this thread.")

    def initialize_shared_session(self):
        """
        Log in once using requests.Session() to get a valid Bearer token,
        CSRF token, and cookies. These will be reused across all threads.
        """
        s = requests.Session()

        # Step 1: Login
        login_payload = {
            "role": "SUPER_ADMIN",
            "username": "lt_certin_superadmin@yopmail.com",
            "password": "Secret@123"
        }
        r = s.post(f"{self.host}{self.LOGIN_URL}", json=login_payload)
        if r.status_code != 200:
            raise Exception(f"❌ Login failed: {r.text}")
        res = r.json()
        if not res.get("success"):
            raise Exception(f"❌ Login unsuccessful: {res.get('message')}")
        print("✅ Login successful.")

        # Step 2: Verify OTP
        otp_payload = {
            "email": "lt_certin_superadmin@yopmail.com",
            "emailOtp": "123456"
        }
        r = s.post(f"{self.host}{self.VERIFY_OTP_URL}", json=otp_payload)
        if r.status_code != 200:
            raise Exception(f"❌ OTP verification failed: {r.text}")
        res = r.json()
        if not res.get("success"):
            raise Exception(f"❌ OTP invalid: {res.get('message')}")
        print("✅ OTP verified successfully.")

        # Store tokens and cookies
        AmbakLoginUser.shared_token = res["data"]["token"]
        AmbakLoginUser.shared_csrf = res["data"]["csrfToken"]
        AmbakLoginUser.shared_cookies = s.cookies.get_dict()

        print("✅ Shared token, CSRF token, and cookies stored successfully.")

    # ----------------------------
    # 🔹 Utility methods for dynamic data
    # ----------------------------
    def generate_fullname(self):
        first = random.choice(["Ain", "Beta", "Cyber", "Hydro", "Mukul", "Zen", "Nova", "Echo"])
        last = random.choice(["Admin", "Tester", "Manager", "Builder", "Chief", "Creator"])
        return f"{first} {last}"

    def generate_email(self):
        timestamp = str(int(time.time() * 1000))
        char = random.choice(string.ascii_lowercase)
        return f"user{timestamp}{char}@yopmail.com"

    def generate_mobile(self):
        start = random.choice(["9", "8", "7", "6"])
        remaining = ''.join(random.choices(string.digits, k=9))
        return start + remaining

    # ----------------------------
    # 🔹 Repeated Task: Create Admin
    # ----------------------------
    @task
    def create_admin(self):
        """
        Create admin accounts repeatedly using the shared Super Admin session.
        """
        token = AmbakLoginUser.shared_token
        csrf = AmbakLoginUser.shared_csrf
        cookies = AmbakLoginUser.shared_cookies

        if not token or not csrf:
            print("⚠️ Shared token/CSRF not initialized yet. Skipping this request.")
            return

        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "csrf-token": csrf
        }

        payload = {
            "fullname": self.generate_fullname(),
            "email": self.generate_email(),
            "mobile": self.generate_mobile(),
            "role": "admin"
        }

        print("\n🔹 Creating Admin with payload:", json.dumps(payload))
        with self.client.post(
            self.CREATE_ADMIN_URL,
            json=payload,
            headers=headers,
            cookies=cookies,  # reuse cookies from shared session
            catch_response=True
        ) as response:
            try:
                res = response.json()
                #print("response.text-->",res)


                if response.status_code == 200 and res.get("success"):
                    print(f"✅ Admin created successfully: {payload['email']}")
                    response.success()
                else:
                    msg = res.get('message', 'Unknown error')
                    response.failure(f"❌ Admin creation failed: {msg}")
            except Exception as e:
                response.failure(f"❌ JSON parse error: {e}")
