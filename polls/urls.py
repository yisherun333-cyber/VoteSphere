from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("polls/", views.poll_list, name="poll_list"),
    path("polls/create/", views.create_poll, name="create_poll"),
    path("polls/<int:poll_id>/", views.poll_detail, name="poll_detail"),
    path("polls/<int:poll_id>/vote/", views.cast_vote, name="cast_vote"),
    path("polls/<int:poll_id>/bookmark/", views.toggle_bookmark, name="toggle_bookmark"),
    path("polls/<int:poll_id>/comment/", views.add_comment, name="add_comment"),
    path("polls/<int:poll_id>/report/", views.report_poll, name="report_poll"),
    path("polls/<int:poll_id>/close/", views.close_poll, name="close_poll"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("notifications/", views.notifications, name="notifications"),
    path("notifications/<int:notification_id>/read/", views.mark_notification_read, name="mark_notification_read"),
    path("accounts/register/", views.register, name="register"),
]
