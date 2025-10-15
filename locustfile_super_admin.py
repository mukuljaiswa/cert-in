from locust import HttpUser, task, between
from utils import generate_fullname, generate_email, generate_mobile
import json

class SuperAdminUser(HttpUser):
    host = "https://api.stage.a-ambak.in"
    wait_time = between(1, 3)
    token = None

    # Single-thread Super Admin
    min_wait = 10000
    max_wait = 10000

    LOGIN_URL = "/api/auth/login"
    VERIFY_OTP_URL = "/api/auth/verify-otp"
    PROFILE_URL = "/api/auth/profile"
    NOTIFICATIONS = "/api/super_admin/notifications"
    GRAPH = "/api/super_admin/graph"
    DASHBOARD = "/api/super_admin/dashboard"
    ADMIN_VIEW_LIST = "/api/super_admin/admin-view-list"
    ADMIN_TOPCARD = "/api/super_admin/admin-topcard"
    CREATE_ADMIN = "/api/super_admin/create-admin"
    LIST_ORG = "/api/super_admin/list-organisations"
    AUDIT_TRAIL = "/api/super_admin/audit-trail-list"
    ACTIVITY_LOGS = "/api/super_admin/activity-logs"
    PROFILE_REQUEST = "/api/super_admin/profile-request-list"

    def on_start(self):
        if not SuperAdminUser.token:
            self.login_and_get_token()
        else:
            self.token = SuperAdminUser.token

    def login_and_get_token(self):
        # Login
        login_payload = {"role":"SUPER_ADMIN","username":"lt_certin_superadmin@yopmail.com","password":"Secret@123"}
        resp = self.client.post(self.LOGIN_URL,json=login_payload)
        res_json = resp.json()
        self.token = None
        if resp.status_code == 200 and res_json.get("success"):
            # Verify OTP
            otp_payload = {"email":"lt_certin_superadmin@yopmail.com","emailOtp":"123456"}
            otp_resp = self.client.post(self.VERIFY_OTP_URL,json=otp_payload)
            otp_json = otp_resp.json()
            if otp_resp.status_code == 200 and otp_json.get("success"):
                self.token = otp_json["data"]["token"]
                SuperAdminUser.token = self.token
                headers = {"Authorization": f"Bearer {self.token}"}
                # Call once per session APIs
                self.client.get(self.PROFILE_URL, headers=headers)
                self.client.get(self.NOTIFICATIONS, headers=headers)
                self.client.get(self.GRAPH, headers=headers)
                self.client.get(self.DASHBOARD, headers=headers)
                self.client.get(self.ADMIN_VIEW_LIST, headers=headers)
                self.client.get(self.ADMIN_TOPCARD, headers=headers)
                self.client.get(self.LIST_ORG, headers=headers)
                self.client.get(self.AUDIT_TRAIL, headers=headers)
                self.client.get(self.ACTIVITY_LOGS, headers=headers)
                self.client.get(self.PROFILE_REQUEST, headers=headers)

    @task
    def create_admin(self):
        headers = {"Authorization": f"Bearer {self.token}"}
        payload = {"fullname":generate_fullname(),"email":generate_email(),"mobile":generate_mobile(),"role":"admin"}
        self.client.post(self.CREATE_ADMIN,json=payload,headers=headers)
        self.client.get(self.PROFILE_URL,headers=headers)
