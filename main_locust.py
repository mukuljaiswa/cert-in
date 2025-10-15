from locust import HttpUser, between
from locustfile_end_user import EndUserTasks
from locustfile_admin  import AdminTasks

# class EndUser(HttpUser):
#     tasks = [EndUserTasks]
#     wait_time = between(1, 3)
#     host = "https://api.stage.a-ambak.in"
#     weight = 3  # 75% of traffic

class AdminUser(HttpUser):
    tasks = [AdminTasks]  # Now using AdminTasks as TaskSet
    wait_time = between(1, 3)
    host = "https://api.stage.a-ambak.in"
    weight = 1  # 25% of traffic


