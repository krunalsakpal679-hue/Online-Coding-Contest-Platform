# leaderboard/admin.py
from django.contrib import admin
from .models import ContestRank

@admin.register(ContestRank)
class ContestRankAdmin(admin.ModelAdmin):
    list_display = (
        'rank', 'user', 'contest', 'score', 
        'penalty', 'problems_solved'
    )
    list_filter = ('contest',)
    ordering = ('rank',)
    readonly_fields = (
        'contest', 'user', 'rank', 'score', 
        'penalty', 'problems_solved', 'last_accepted'
    )
