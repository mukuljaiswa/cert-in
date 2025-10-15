from locust import HttpUser, task, between
from utils import read_csv, get_cyclic_user
import json

class AuditorUser(HttpUser):
    host = "https://api.stage.a-ambak.in"
    wait_time = between(1,3)
    users = read_csv("users_data/auditor.csv")
    user_index = 0

    LOGIN_URL = "/api/auth/login"
    VERIFY_OTP_URL = "/api/auth/verify-otp"
    PROFILE_URL = "/api/auth/profile"
    MASTER_DATA = "/api/common/master-data"
    NOTIFICATIONS = "/api/auditing_org/notifications?limit=5"
    DASHBOARD = "/api/auditing_org/dashboard"
    INITIATE_AUDIT = "/api/auditing_org/initiate-audit"
    AUDIT_LIST = "/api/auditing_org/audit-list?page=1"
    AUDIT_UPDATE = "/api/auditing_org/audit-update/66651735-53de-4887-b8f7-83f8cad60038"

    def on_start(self):
        self.user_index += 1
        self.cred = get_cyclic_user(AuditorUser.users, self.user_index)
        self.token = None
        self.login()

    def login(self):
        payload = {"role":"AUDITOR","username":self.cred["email"],"password":self.cred["password"]}
        resp = self.client.post(self.LOGIN_URL,json=payload)
        self.token = resp.json()["data"]["token"]
        self.client.post(self.VERIFY_OTP_URL,json={"email":self.cred["email"],"emailOtp":"123456"})
        headers = {"Authorization": f"Bearer {self.token}"}
        self.client.get(self.PROFILE_URL,headers=headers)
        self.client.get(self.MASTER_DATA,headers=headers)
        self.client.get(self.NOTIFICATIONS,headers=headers)
        self.client.get(self.DASHBOARD,headers=headers)

    @task
    def auditor_tasks(self):
        headers = {"Authorization": f"Bearer {self.token}"}
        self.client.post(self.INITIATE_AUDIT,json={"audit_number":"AUD202510396982"},headers=headers)
        self.client.get(self.AUDIT_LIST,headers=headers)
        self.client.patch(self.AUDIT_UPDATE,headers=headers)
        self.client.get(self.PROFILE_URL,headers=headers)
