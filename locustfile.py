
from locust import HttpUser, task, between


class TeamNestUser(HttpUser):

    # Each user waits 2-5 seconds between tasks
    wait_time = between(2, 5)

    # Homepage
    @task(3)
    def homepage(self):
        self.client.get(
            "/",
            name="Homepage"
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
