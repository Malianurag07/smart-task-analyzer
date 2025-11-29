from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework import generics 
from .models import Task
from .serializers import TaskSerializer

# 1. The View for the Homepage
def index(request):
    return render(request, 'index.html')

# 2. The API View to Analyze and Sort Tasks (POST)
class AnalyzeTasksView(APIView):
    """
    POST /api/tasks/analyze/
    Accepts a list of tasks, saves them, and returns them sorted by priority.
    """
    def post(self, request):
        # Allow single task or list of tasks
        is_many = isinstance(request.data, list)
        
        serializer = TaskSerializer(data=request.data, many=is_many)
        if serializer.is_valid():
            # Save the tasks to the database
            tasks = serializer.save()
            
            # If we created a list, we sort them by our custom algorithm
            if is_many:
                # Python sort because the logic is too complex for basic SQL ordering
                sorted_tasks = sorted(
                    tasks, 
                    key=lambda t: t.calculate_priority_score(), 
                    reverse=True # Highest score first
                )
                # Re-serialize to return data with scores
                return_serializer = TaskSerializer(sorted_tasks, many=True)
                return Response(return_serializer.data, status=status.HTTP_201_CREATED)
            
            return Response(serializer.data, status=status.HTTP_201_CREATED)
            
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# 3. The API View to Get All Tasks (GET)
class SuggestTasksView(APIView):
    """
    GET /api/tasks/suggest/
    Returns ALL tasks sorted by priority so the Dashboard can calculate stats.
    """
    def get(self, request):
        # Return ALL tasks (completed and incomplete) for the dashboard stats
        tasks = Task.objects.all()
        
        # Sort by our Smart Balance Algorithm
        sorted_tasks = sorted(
            tasks, 
            key=lambda t: t.calculate_priority_score(), 
            reverse=True
        )
        
        serializer = TaskSerializer(sorted_tasks, many=True)
        return Response(serializer.data)

# 4. The View to Update Tasks (PATCH) - Fixed Typo Here
class TaskUpdateView(generics.UpdateAPIView):
    """
    PATCH /api/tasks/<pk>/
    Update a task's details (like completion status).
    """
    queryset = Task.objects.all()
    serializer_class = TaskSerializer # <--- Typo fixed (was TaskSerialize)