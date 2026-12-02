from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Project, ProjectMember, Task, TaskSubmission


class TaskAssignmentTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user("owner", password="password")
        self.member = User.objects.create_user("member", password="password")
        self.other = User.objects.create_user("other", password="password")
        self.project = Project.objects.create(
            owner_name=self.owner,
            title="Test Project",
            desc="Description",
            team_size=3,
            category="Development",
            overview="Overview",
        )
        self.owner_membership = ProjectMember.objects.create(
            project=self.project,
            user=self.owner,
            role="Owner",
        )
        self.member_membership = ProjectMember.objects.create(
            project=self.project,
            user=self.member,
            role="Developer",
        )

    def test_owner_can_assign_task_to_project_member(self):
        self.client.login(username="owner", password="password")

        response = self.client.post(
            reverse("task_assign"),
            {
                "project": self.project.pk,
                "member": self.member_membership.pk,
                "title": "Build the feature",
                "desc": "Implement and test it",
                "deadline": "2026-12-15",
            },
        )

        self.assertRedirects(response, reverse("task_view"))
        task = Task.objects.get(title="Build the feature")
        self.assertEqual(task.project, self.project)
        self.assertEqual(task.assigned_to, self.member_membership)
        self.assertEqual(task.assigned_by, self.owner_membership)

    def test_member_from_another_project_cannot_be_assigned(self):
        other_project = Project.objects.create(
            owner_name=self.other,
            title="Other Project",
            desc="Description",
            team_size=2,
            category="Development",
            overview="Overview",
        )
        other_membership = ProjectMember.objects.create(
            project=other_project,
            user=self.other,
            role="Owner",
        )
        self.client.login(username="owner", password="password")

        response = self.client.post(
            reverse("task_assign"),
            {
                "project": self.project.pk,
                "member": other_membership.pk,
                "title": "Invalid assignment",
                "desc": "Should not be created",
                "deadline": "2026-12-15",
            },
        )

        self.assertEqual(response.status_code, 404)
        self.assertFalse(Task.objects.filter(title="Invalid assignment").exists())


class TaskSubmissionTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user("task_owner", password="password")
        self.member = User.objects.create_user("task_member", password="password")
        self.other = User.objects.create_user("other_member", password="password")
        self.project = Project.objects.create(
            owner_name=self.owner,
            title="Submission Project",
            desc="Description",
            team_size=3,
            category="Development",
            overview="Overview",
        )
        self.owner_membership = ProjectMember.objects.create(
            project=self.project,
            user=self.owner,
            role="Owner",
        )
        self.member_membership = ProjectMember.objects.create(
            project=self.project,
            user=self.member,
            role="Developer",
        )
        self.task = Task.objects.create(
            project=self.project,
            assigned_to=self.member_membership,
            assigned_by=self.owner_membership,
            title="Complete the feature",
            desc="Implement the feature",
            deadline="2026-12-15T00:00:00Z",
        )

    # def test_assignee_can_submit_task_for_review(self):
    #     self.client.login(username="task_member", password="password")

    #     response = self.client.post(
    #         reverse("task_submit", args=[self.task.pk]),
    #         {
    #             "desc": "Feature implemented and tested",
    #             "url": "https://example.com/change",
    #         },
    #     )

    #     self.assertRedirects(
    #         response,
    #         f"{reverse('task_view')}?tab=assigned_to_me",
    #     )
    #     submission = TaskSubmission.objects.get(task=self.task)
    #     self.assertEqual(submission.desc, "Feature implemented and tested")
    #     self.assertEqual(submission.url, "https://example.com/change")
    #     self.task.refresh_from_db()
    #     self.assertEqual(self.task.status, "Submitted")

    # def test_other_user_cannot_submit_task(self):
    #     self.client.login(username="other_member", password="password")

    #     response = self.client.post(
    #         reverse("task_submit", args=[self.task.pk]),
    #         {"desc": "Unauthorized submission"},
    #     )

    #     self.assertEqual(response.status_code, 404)
    #     self.assertFalse(TaskSubmission.objects.filter(task=self.task).exists())

    def test_submissions_tab_displays_when_selected(self):
        TaskSubmission.objects.create(
            task=self.task,
            desc="Completed work ready for review",
        )
        self.client.login(username="task_owner", password="password")

        response = self.client.get(
            f"{reverse('task_view')}?tab=submissions",
        )

        self.assertContains(
            response,
            'id="tabReview" class="search-panel is-active"',
        )
        self.assertContains(response, "Completed work ready for review")

    def test_assigned_task_panels_use_distinct_detail_targets(self):
        self.client.login(username="task_member", password="password")

        response = self.client.get(
            reverse("task_view"),
            {"tab": "assigned_to_me"},
        )

        self.assertContains(
            response,
            f'aria-controls="task-details-assigned-by-{self.task.pk}"',
        )
        self.assertContains(
            response,
            f'aria-controls="task-details-assigned-to-{self.task.pk}"',
        )
