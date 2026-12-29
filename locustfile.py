
from locust import HttpUser, task, between


class TeamNestUser(HttpUser):

    # Each user waits 2-5 seconds between tasks
    wait_time = between(2, 5)
    def on_start(self):
        response = self.client.post(
            "signin/",
            data={
                "username": "testuser",
                "password": "testpassword",
            },
            allow_redirects=True,
        )

    # Homepage
    @task(3)
    def homepage(self):
        self.client.get(
            "/dashboard/",
            name="Dashboard"
        )

    # Discover projects
    @task(5)
    def discover_projects(self):
        self.client.get(
            "/feed/",
            name="Discover Projects"
        )

    # Search page
    @task(2)
    def search_projects(self):
        self.client.get(
            "/search/",
            name="Search Projects"
        )
