# problems/urls.py
from django.urls import path
from .views import (
    ProblemListView, ProblemDetailView, 
    ProblemCreateView, ProblemEditView, ProblemDeleteView
)

app_name = 'problems'

urlpatterns = [
    path('', ProblemListView.as_view(), name='list'),
    path('create/', ProblemCreateView.as_view(), name='create'),
    path('<slug:slug>/', ProblemDetailView.as_view(), name='detail'),
    path('<slug:slug>/edit/', ProblemEditView.as_view(), name='edit'),
    path('<slug:slug>/delete/', ProblemDeleteView.as_view(), name='delete'),
]
