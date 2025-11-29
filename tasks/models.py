from django.db import models
from datetime import date

from django.db import models
from datetime import date, timedelta

class Task(models.Model):
    title = models.CharField(max_length=200)
    due_date = models.DateField(null=True, blank=True)
    estimated_hours = models.FloatField(default=1.0)
    importance = models.IntegerField(
        default=5, 
        choices=[(i, i) for i in range(1, 11)],
        help_text="1-10 scale (10 is most important)"
    )
    dependencies = models.ManyToManyField(
        'self', 
        symmetrical=False, 
        blank=True, 
        related_name='blocked_by'
    )
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def _get_business_days(self, start_date, end_date):
        """
        Bonus: Date Intelligence.
        Calculates working days between dates, excluding weekends.
        """
        day_diff = (end_date - start_date).days
        working_days = 0
        for i in range(day_diff + 1):
            day = start_date + timedelta(days=i)
            # 5 = Saturday, 6 = Sunday
            if day.weekday() < 5:
                working_days += 1
        return working_days

    def calculate_priority_score(self):
        """
        Calculates the Smart Balance score with Date Intelligence.
        """
        today = date.today()
        
        # --- BONUS: DATE INTELLIGENCE ---
        if self.due_date:
            raw_days = (self.due_date - today).days
            if raw_days < 0:
                # Overdue: Keep raw count (crisis mode doesn't care about weekends)
                urgency_value = raw_days
            else:
                # Future: Use business days (don't panic over a weekend due date)
                urgency_value = self._get_business_days(today, self.due_date)
        else:
            urgency_value = 5 # Default "safe" buffer

        # Importance & Effort
        importance_score = self.importance
        effort_score = self.estimated_hours
        
        # Dependency Count
        try:
            dependency_impact = self.blocked_by.count()
        except:
            dependency_impact = 0

        # Weights
        W_IMPORTANCE = 12.0
        W_EFFORT = 5.0     
        W_DEPENDENCY = 8.0
        
        score = 0
        
        # A. Urgency Logic (Updated with Business Days)
        if urgency_value < 0:
            # OVERDUE (Crisis Mode)
            score += 200 + (abs(urgency_value) * 10)
        elif urgency_value == 0:
            # DUE TODAY
            score += 150
        elif urgency_value <= 2:
             # VERY URGENT (1-2 business days left)
             score += 100
        else:
            # DECAY (More time = lower score)
            score += (100 / max(1, urgency_value)) * 1.5

        # B. Importance
        score += importance_score * W_IMPORTANCE

        # C. Effort (Inverted - Quick Wins)
        score += (10 / max(1, effort_score)) * W_EFFORT

        # D. Dependencies
        score += dependency_impact * W_DEPENDENCY

        return round(score, 2)

    def __str__(self):
        return f"{self.title}"


