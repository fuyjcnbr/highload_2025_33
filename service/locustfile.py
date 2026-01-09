import json
import random
from locust import HttpUser, task, between
# from locust.events import request_failure

LEN = 5
ALPHABET = "123456789"


# def on_failure(request_type, name, response_time, exception, **kwargs):
#     print(exception.request.url)
#     print(exception.response.status_code)
#     print(exception.response.content)
#
# request_failure += on_failure


class LocustTestUserSearch(HttpUser):
    # wait_time = between(0.5, 1)

    @task
    def get_test_data(self):
        response = self.client.get(
            "/get_test_data",
            # data=js.encode("utf-8"),
            # headers=headers,
        )

    @task
    def get_user_data(self):
        user_id = ''.join(random.choice(ALPHABET) for _ in range(LEN))
        response = self.client.get(
            f"/{user_id}/get_user_data",
            # data=js.encode("utf-8"),
            # headers=headers,
        )
