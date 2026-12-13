from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Category, Poll, PollOption, Vote, VoteSelection

User = get_user_model()


class VoteSphereTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="tester", password="StrongPass123!")
        self.category = Category.objects.create(name="Technology", slug="technology")
        self.poll = Poll.objects.create(
            creator=self.user, category=self.category, title="Best language?",
            voting_type=Poll.VotingType.SINGLE
        )
        self.first = PollOption.objects.create(poll=self.poll, text="Python", position=0)
        self.second = PollOption.objects.create(poll=self.poll, text="JavaScript", position=1)

    def test_homepage_loads(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)

    def test_poll_detail_loads(self):
        response = self.client.get(reverse("poll_detail", args=[self.poll.id]))
        self.assertEqual(response.status_code, 200)

    def test_login_required_to_vote(self):
        response = self.client.post(
            reverse("cast_vote", args=[self.poll.id]), {"option_ids": str(self.first.id)}
        )
        self.assertEqual(response.status_code, 302)

    def test_user_can_vote_once(self):
        self.client.login(username="tester", password="StrongPass123!")
        url = reverse("cast_vote", args=[self.poll.id])
        response = self.client.post(url, {"option_ids": str(self.first.id)})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Vote.objects.filter(poll=self.poll, user=self.user).count(), 1)
        self.client.post(url, {"option_ids": str(self.second.id)})
        self.assertEqual(Vote.objects.filter(poll=self.poll, user=self.user).count(), 1)

    def test_vote_selection_is_saved(self):
        self.client.login(username="tester", password="StrongPass123!")
        self.client.post(
            reverse("cast_vote", args=[self.poll.id]), {"option_ids": str(self.first.id)}
        )
        self.assertEqual(VoteSelection.objects.filter(option=self.first).count(), 1)
