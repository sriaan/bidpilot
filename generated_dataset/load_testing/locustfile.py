from locust import HttpUser, task, between

class TechwaveAgentUser(HttpUser):
    wait_time = between(1, 3)

    @task
    def ask_agent(self):
        self.client.post(
            "/ask",
            json={
                "question": "Is Initech an active client?"
            }
        )