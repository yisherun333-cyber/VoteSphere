from collections import Counter
from datetime import datetime

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db import IntegrityError, transaction
from django.db.models import Count, Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import CommentForm, PollCreateForm, ReportForm
from .models import (
    Bookmark,
    Category,
    Comment,
    Notification,
    Poll,
    PollOption,
    Report,
    Vote,
    VoteSelection,
)


def visible_polls(user):
    qs = Poll.objects.select_related("creator", "category").annotate(
        total_votes=Count("votes", distinct=True)
    )
    if not user.is_authenticated:
        return qs.filter(visibility=Poll.Visibility.PUBLIC, status=Poll.Status.ACTIVE)
    return qs.filter(
        Q(visibility=Poll.Visibility.PUBLIC, status=Poll.Status.ACTIVE)
        | Q(creator=user)
        | Q(visibility=Poll.Visibility.UNLISTED, votes__user=user)
    ).distinct()


def home(request):
    polls = visible_polls(request.user)
    latest = polls.order_by("-created_at")[:6]
    trending = polls.filter(status=Poll.Status.ACTIVE).order_by("-total_votes", "-created_at")[:5]
    categories = Category.objects.annotate(poll_total=Count("polls")).order_by("name")
    stats = {
        "polls": Poll.objects.filter(status=Poll.Status.ACTIVE, visibility=Poll.Visibility.PUBLIC).count(),
        "votes": Vote.objects.count(),
        "members": Poll.objects.values("creator_id").distinct().count(),
    }
    return render(request, "polls/home.html", {
        "latest_polls": latest,
        "trending_polls": trending,
        "categories": categories,
        "stats": stats,
    })


def poll_list(request):
    polls = visible_polls(request.user)
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "").strip()
    sort = request.GET.get("sort", "newest")
    if query:
        polls = polls.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if category.isdigit():
        polls = polls.filter(category_id=int(category))
    if sort == "popular":
        polls = polls.order_by("-total_votes", "-created_at")
    elif sort == "closing":
        polls = polls.filter(ends_at__isnull=False).order_by("ends_at")
    else:
        polls = polls.order_by("-created_at")
    return render(request, "polls/poll_list.html", {
        "polls": polls,
        "categories": Category.objects.all(),
        "query": query,
        "selected_category": category,
        "sort": sort,
    })


@login_required
def create_poll(request):
    if request.method == "POST":
        form = PollCreateForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            poll = Poll.objects.create(
                creator=request.user,
                category=data["category"],
                title=data["title"],
                description=data["description"],
                voting_type=data["voting_type"],
                visibility=data["visibility"],
                allow_comments=data["allow_comments"],
                ends_at=data["ends_at"],
            )
            PollOption.objects.bulk_create([
                PollOption(poll=poll, text=text, position=index)
                for index, text in enumerate(data["options"])
            ])
            messages.success(request, "Your poll has been published.")
            return redirect("poll_detail", poll_id=poll.id)
    else:
        form = PollCreateForm()
    return render(request, "polls/create_poll.html", {"form": form})


def poll_detail(request, poll_id):
    poll = get_object_or_404(
        Poll.objects.select_related("creator", "category").prefetch_related("options"),
        id=poll_id,
    )
    if poll.visibility == Poll.Visibility.UNLISTED:
        if not request.user.is_authenticated or (
            request.user != poll.creator and not poll.votes.filter(user=request.user).exists()
        ):
            return HttpResponseForbidden("This unlisted poll is not available to your account.")
    if poll.status == Poll.Status.DRAFT and request.user != poll.creator:
        return HttpResponseForbidden("This poll is not published.")

    options = list(poll.options.all())
    total_votes = poll.votes.count()
    chart_data = []

    # Ranked ballots award more points to higher-ranked options. Each option's
    # percentage is its share of all points, so the percentages add up to 100%.
    if poll.voting_type == Poll.VotingType.RANKED:
        option_points = {option.id: 0 for option in options}
        option_selections = {option.id: 0 for option in options}
        ranked_rows = (
            VoteSelection.objects.filter(vote__poll=poll, rank__isnull=False)
            .values("option_id", "rank")
            .annotate(entries=Count("id"))
        )
        option_count = len(options)
        for row in ranked_rows:
            points_per_entry = max(option_count - row["rank"] + 1, 1)
            option_points[row["option_id"]] += points_per_entry * row["entries"]
            option_selections[row["option_id"]] += row["entries"]

        total_points = sum(option_points.values())
        for option in options:
            points = option_points[option.id]
            percentage = round(points / total_points * 100, 1) if total_points else 0.0
            chart_data.append({
                "label": option.text,
                "votes": option_selections[option.id],
                "score": points,
                "percentage": max(0.0, min(100.0, percentage)),
            })
    else:
        selection_counts = dict(
            VoteSelection.objects.filter(vote__poll=poll)
            .values("option_id")
            .annotate(total=Count("id"))
            .values_list("option_id", "total")
        )
        total_selections = sum(selection_counts.values())
        for option in options:
            count = selection_counts.get(option.id, 0)
            percentage = round(count / total_selections * 100, 1) if total_selections else 0.0
            chart_data.append({
                "label": option.text,
                "votes": count,
                "score": count,
                "percentage": max(0.0, min(100.0, percentage)),
            })

    user_vote = None
    bookmarked = False
    if request.user.is_authenticated:
        user_vote = poll.votes.filter(user=request.user).prefetch_related("selections__option").first()
        bookmarked = Bookmark.objects.filter(user=request.user, poll=poll).exists()

    comment_form = CommentForm()
    comments = poll.comments.select_related("author").all() if poll.allow_comments else []
    report_form = ReportForm()
    return render(request, "polls/poll_detail.html", {
        "poll": poll,
        "options": options,
        "total_votes": total_votes,
        "chart_data": chart_data,
        "user_vote": user_vote,
        "bookmarked": bookmarked,
        "comment_form": comment_form,
        "comments": comments,
        "report_form": report_form,
    })


@login_required
@require_POST
def cast_vote(request, poll_id):
    poll = get_object_or_404(Poll, id=poll_id)
    if not poll.is_open:
        messages.error(request, "This poll is not currently accepting votes.")
        return redirect("poll_detail", poll_id=poll.id)
    if poll.votes.filter(user=request.user).exists():
        messages.info(request, "You have already voted in this poll.")
        return redirect("poll_detail", poll_id=poll.id)

    valid_ids = set(poll.options.values_list("id", flat=True))
    selected_ids = []
    ranks = {}

    if poll.voting_type == Poll.VotingType.RANKED:
        raw = request.POST.getlist("ranked_option")
        try:
            pairs = [item.split(":") for item in raw if item]
            ranks = {int(option_id): int(rank) for option_id, rank in pairs}
            selected_ids = list(ranks.keys())
            rank_values = sorted(ranks.values())
            if not selected_ids or any(option_id not in valid_ids for option_id in selected_ids):
                raise ValueError
            if len(rank_values) != len(set(rank_values)) or rank_values != list(range(1, len(rank_values) + 1)):
                raise ValueError
        except (ValueError, TypeError):
            messages.error(request, "Please rank the selected options correctly.")
            return redirect("poll_detail", poll_id=poll.id)
    else:
        raw_ids = request.POST.getlist("option_ids")
        try:
            selected_ids = list(dict.fromkeys(int(value) for value in raw_ids))
        except ValueError:
            selected_ids = []
        if not selected_ids or any(option_id not in valid_ids for option_id in selected_ids):
            messages.error(request, "Choose at least one valid option.")
            return redirect("poll_detail", poll_id=poll.id)
        if poll.voting_type == Poll.VotingType.SINGLE and len(selected_ids) != 1:
            messages.error(request, "This poll accepts exactly one answer.")
            return redirect("poll_detail", poll_id=poll.id)

    try:
        with transaction.atomic():
            vote = Vote.objects.create(poll=poll, user=request.user)
            VoteSelection.objects.bulk_create([
                VoteSelection(
                    vote=vote,
                    option_id=option_id,
                    rank=ranks.get(option_id) if poll.voting_type == Poll.VotingType.RANKED else None,
                )
                for option_id in selected_ids
            ])
            if poll.creator_id != request.user.id:
                Notification.objects.create(
                    user=poll.creator,
                    message=f"{request.user.username} voted in your poll: {poll.title[:100]}",
                    url=f"/polls/{poll.id}/",
                )
    except IntegrityError:
        messages.info(request, "A vote has already been recorded for your account.")
    else:
        messages.success(request, "Your vote has been recorded.")
    return redirect("poll_detail", poll_id=poll.id)


@login_required
@require_POST
def toggle_bookmark(request, poll_id):
    poll = get_object_or_404(Poll, id=poll_id)
    bookmark, created = Bookmark.objects.get_or_create(user=request.user, poll=poll)
    if not created:
        bookmark.delete()
        messages.info(request, "Poll removed from your bookmarks.")
    else:
        messages.success(request, "Poll saved to your bookmarks.")
    return redirect("poll_detail", poll_id=poll.id)


@login_required
@require_POST
def add_comment(request, poll_id):
    poll = get_object_or_404(Poll, id=poll_id)
    if not poll.allow_comments:
        return HttpResponseForbidden("Comments are disabled for this poll.")
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.poll = poll
        comment.author = request.user
        comment.save()
        if poll.creator_id != request.user.id:
            Notification.objects.create(
                user=poll.creator,
                message=f"{request.user.username} commented on: {poll.title[:100]}",
                url=f"/polls/{poll.id}/",
            )
        messages.success(request, "Your comment has been added.")
    else:
        messages.error(request, "Please enter a valid comment.")
    return redirect("poll_detail", poll_id=poll.id)


@login_required
@require_POST
def report_poll(request, poll_id):
    poll = get_object_or_404(Poll, id=poll_id)
    form = ReportForm(request.POST)
    if form.is_valid():
        report, created = Report.objects.get_or_create(
            poll=poll,
            reporter=request.user,
            defaults=form.cleaned_data,
        )
        if created:
            messages.success(request, "Thank you. Your report was sent to moderators.")
        else:
            messages.info(request, "You have already reported this poll.")
    else:
        messages.error(request, "Please select a report reason.")
    return redirect("poll_detail", poll_id=poll.id)


@login_required
@require_POST
def close_poll(request, poll_id):
    poll = get_object_or_404(Poll, id=poll_id, creator=request.user)
    poll.status = Poll.Status.CLOSED
    poll.save(update_fields=["status", "updated_at"])
    messages.success(request, "Your poll has been closed.")
    return redirect("poll_detail", poll_id=poll.id)


@login_required
def dashboard(request):
    created = Poll.objects.filter(creator=request.user).annotate(
        total_votes=Count("votes", distinct=True)
    )
    voted = Poll.objects.filter(votes__user=request.user).distinct().order_by("-votes__cast_at")
    bookmarks = Poll.objects.filter(bookmarks__user=request.user).distinct()
    return render(request, "polls/dashboard.html", {
        "created_polls": created,
        "voted_polls": voted,
        "bookmarked_polls": bookmarks,
        "unread_count": request.user.notifications.filter(is_read=False).count(),
    })


@login_required
def notifications(request):
    items = request.user.notifications.all()
    return render(request, "polls/notifications.html", {"notifications": items})


@login_required
@require_POST
def mark_notification_read(request, notification_id):
    item = get_object_or_404(Notification, id=notification_id, user=request.user)
    item.is_read = True
    item.save(update_fields=["is_read"])
    if item.url.startswith("/"):
        return redirect(item.url)
    return redirect("notifications")


def register(request):
    if request.user.is_authenticated:
        return redirect("home")
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Welcome to VoteSphere. Your account is ready.")
            return redirect("home")
    else:
        form = UserCreationForm()
    return render(request, "registration/register.html", {"form": form})
