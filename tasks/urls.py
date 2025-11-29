from django.urls import path
# CRITICAL FIX: Add 'TaskUpdateView' to the imports below
from .views import AnalyzeTasksView, SuggestTasksView, index, TaskUpdateView

urlpatterns = [
    path('', index, name='index'),
    path('analyze/', AnalyzeTasksView.as_view(), name='analyze-tasks'),
    path('suggest/', SuggestTasksView.as_view(), name='suggest-tasks'),
    
    # This URL handles the "Mark as Complete" requests
    path('<int:pk>/', TaskUpdateView.as_view(), name='task-update'),
]