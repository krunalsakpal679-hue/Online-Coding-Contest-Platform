# leaderboard/urls.py
from django.urls import path
from .views import GlobalLeaderboardView, ContestLeaderboardView

app_name = 'leaderboard'

urlpatterns = [
    path('', GlobalLeaderboardView.as_view(), name='global'),
    path('contest/<slug:slug>/', ContestLeaderboardView.as_view(), name='contest'),
]
