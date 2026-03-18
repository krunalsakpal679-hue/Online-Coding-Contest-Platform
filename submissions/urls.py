# submissions/urls.py
from django.urls import path
from .views import SubmitView, SubmissionDetailView, SubmissionHistoryView, AllSubmissionsView

app_name = 'submissions'

urlpatterns = [
    path('', SubmissionHistoryView.as_view(), name='history'),
    path('all/', AllSubmissionsView.as_view(), name='all'),
    path('<int:pk>/', SubmissionDetailView.as_view(), name='detail'),
    path('submit/<slug:problem_slug>/', SubmitView.as_view(), name='submit'),
    path('submit/<slug:problem_slug>/<slug:contest_slug>/', SubmitView.as_view(), name='submit_contest'),
]
