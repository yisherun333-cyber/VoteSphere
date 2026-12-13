from django.contrib import admin
from .models import (
    Bookmark, Category, Comment, Notification, Poll, PollOption,
    Report, Vote, VoteSelection,
)


class PollOptionInline(admin.TabularInline):
    model = PollOption
    extra = 0


@admin.register(Poll)
class PollAdmin(admin.ModelAdmin):
    list_display = ("title", "creator", "category", "voting_type", "status", "created_at")
    list_filter = ("status", "voting_type", "category", "visibility")
    search_fields = ("title", "description", "creator__username")
    inlines = [PollOptionInline]


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("name",)}


admin.site.register(Comment)
admin.site.register(Vote)
admin.site.register(VoteSelection)
admin.site.register(Bookmark)
admin.site.register(Report)
admin.site.register(Notification)
