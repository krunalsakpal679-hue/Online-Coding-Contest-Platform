# contests/urls.py
from django.urls import path
from .views import (
    ContestListView, ContestDetailView, ContestCreateView, 
    ContestEditView, ContestJoinView, ContestLeaveView, ContestProblemsView
)

app_name = 'contests'

urlpatterns = [
    path('', ContestListView.as_view(), name='list'),
    path('create/', ContestCreateView.as_view(), name='create'),
    path('<slug:slug>/', ContestDetailView.as_view(), name='detail'),
    path('<slug:slug>/join/', ContestJoinView.as_view(), name='join'),
    path('<slug:slug>/leave/', ContestLeaveView.as_view(), name='leave'),
    path('<slug:slug>/problems/', ContestProblemsView.as_view(), name='problems'),
    path('<slug:slug>/edit/', ContestEditView.as_view(), name='edit'),
]
