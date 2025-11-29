from django.test import TestCase
from .models import Task
from datetime import date, timedelta

class TaskScoringTests(TestCase):
    def setUp(self):
        # Create a baseline task for comparison
        self.today = date.today()
        
    def test_urgency_scoring(self):
        """
        Test that a task due tomorrow has a higher score than a task due in 30 days.
        """
        urgent_task = Task.objects.create(
            title="Urgent",
            due_date=self.today + timedelta(days=1),
            importance=5
        )
        relaxed_task = Task.objects.create(
            title="Relaxed",
            due_date=self.today + timedelta(days=30),
            importance=5
        )
        
        print(f"\nUrgent Score: {urgent_task.calculate_priority_score()}")
        print(f"Relaxed Score: {relaxed_task.calculate_priority_score()}")
        
        self.assertTrue(
            urgent_task.calculate_priority_score() > relaxed_task.calculate_priority_score(),
            "Urgent tasks should have higher scores"
        )

    def test_importance_impact(self):
        """
        Test that importance (10 vs 1) drastically changes the score.
        """
        important_task = Task.objects.create(
            title="Important",
            due_date=self.today + timedelta(days=7),
            importance=10
        )
        trivial_task = Task.objects.create(
            title="Trivial",
            due_date=self.today + timedelta(days=7),
            importance=1
        )
        
        self.assertTrue(
            important_task.calculate_priority_score() > trivial_task.calculate_priority_score(),
            "High importance should result in higher score"
        )

    def test_overdue_crisis_boost(self):
        """
        Test that overdue tasks get a massive score boost (Crisis Mode).
        """
        # Task due yesterday
        overdue_task = Task.objects.create(
            title="Late!",
            due_date=self.today - timedelta(days=1),
            importance=5
        )
        # Task due today
        normal_task = Task.objects.create(
            title="On Time",
            due_date=self.today,
            importance=5
        )
        
        self.assertTrue(
            overdue_task.calculate_priority_score() > normal_task.calculate_priority_score(),
            "Overdue tasks must be the highest priority"
        )