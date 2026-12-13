from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils import timezone


class Category(models.Model):
    name = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(max_length=70, unique=True)
    description = models.CharField(max_length=180, blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Poll(models.Model):
    class VotingType(models.TextChoices):
        SINGLE = "single", "Single choice"
        MULTIPLE = "multiple", "Multiple choice"
        RANKED = "ranked", "Ranked choice"

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        ACTIVE = "active", "Active"
        CLOSED = "closed", "Closed"

    class Visibility(models.TextChoices):
        PUBLIC = "public", "Public"
        UNLISTED = "unlisted", "Unlisted"

    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="created_polls"
    )
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="polls"
    )
    title = models.CharField(max_length=180)
    description = models.TextField(blank=True, max_length=2000)
    voting_type = models.CharField(
        max_length=12, choices=VotingType.choices, default=VotingType.SINGLE
    )
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.ACTIVE
    )
    visibility = models.CharField(
        max_length=10, choices=Visibility.choices, default=Visibility.PUBLIC
    )
    allow_comments = models.BooleanField(default=True)
    starts_at = models.DateTimeField(default=timezone.now)
    ends_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "created_at"]),
            models.Index(fields=["category", "status"]),
        ]

    def __str__(self):
        return self.title

    @property
    def is_open(self):
        now = timezone.now()
        return (
            self.status == self.Status.ACTIVE
            and self.starts_at <= now
            and (self.ends_at is None or self.ends_at > now)
        )

    @property
    def is_expired(self):
        return self.ends_at is not None and self.ends_at <= timezone.now()

    @property
    def vote_count(self):
        return self.votes.count()


class PollOption(models.Model):
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name="options")
    text = models.CharField(max_length=180)
    position = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["position", "id"]
        constraints = [
            models.UniqueConstraint(fields=["poll", "position"], name="unique_poll_option_position")
        ]

    def __str__(self):
        return self.text

    @property
    def selection_count(self):
        return self.selections.count()


class Vote(models.Model):
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name="votes")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="votes"
    )
    cast_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-cast_at"]
        constraints = [
            models.UniqueConstraint(fields=["poll", "user"], name="one_vote_per_user_per_poll")
        ]

    def __str__(self):
        return f"{self.user} — {self.poll}"


class VoteSelection(models.Model):
    vote = models.ForeignKey(Vote, on_delete=models.CASCADE, related_name="selections")
    option = models.ForeignKey(
        PollOption, on_delete=models.CASCADE, related_name="selections"
    )
    rank = models.PositiveSmallIntegerField(null=True, blank=True)

    class Meta:
        ordering = ["rank", "id"]
        constraints = [
            models.UniqueConstraint(fields=["vote", "option"], name="unique_option_per_vote"),
            models.UniqueConstraint(
                fields=["vote", "rank"],
                condition=Q(rank__isnull=False),
                name="unique_rank_per_vote",
            ),
        ]

    def __str__(self):
        return f"{self.option} ({self.vote})"


class Comment(models.Model):
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="poll_comments"
    )
    body = models.TextField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"Comment by {self.author} on {self.poll}"


class Bookmark(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookmarks"
    )
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name="bookmarks")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["user", "poll"], name="unique_user_poll_bookmark")
        ]

    def __str__(self):
        return f"{self.user} saved {self.poll}"


class Report(models.Model):
    class Reason(models.TextChoices):
        SPAM = "spam", "Spam"
        MISLEADING = "misleading", "Misleading information"
        ABUSE = "abuse", "Abusive content"
        OTHER = "other", "Other"

    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name="reports")
    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="poll_reports"
    )
    reason = models.CharField(max_length=15, choices=Reason.choices)
    details = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["poll", "reporter"], name="one_report_per_user_poll")
        ]

    def __str__(self):
        return f"{self.get_reason_display()} report: {self.poll.title}"


class Notification(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications"
    )
    message = models.CharField(max_length=220)
    url = models.CharField(max_length=250, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.message
