from rest_framework import serializers
from .models import Task
from datetime import date

class TaskSerializer(serializers.ModelSerializer):
    # These fields are calculated on the fly, not stored in DB
    priority_score = serializers.FloatField(source='calculate_priority_score', read_only=True)
    explanation = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = [
            'id', 'title', 'due_date', 'estimated_hours', 
            'importance', 'completed', 'dependencies', 
            'priority_score', 'explanation'
        ]
        
    def get_explanation(self, obj):
        """
        Generates a human-readable reason for the score.
        """
        reasons = []
        
        # 1. Check Urgency
        if obj.due_date:
            days_left = (obj.due_date - date.today()).days
            if days_left < 0:
                reasons.append(f"OVERDUE by {abs(days_left)} days!")
            elif days_left == 0:
                reasons.append("Due TODAY")
            elif days_left <= 3:
                reasons.append(f"Urgent: Due in {days_left} days")
        
        # 2. Check Importance
        if obj.importance >= 8:
            reasons.append("High Importance")
            
        # 3. Check Dependencies
        blocked_count = obj.blocked_by.count()
        if blocked_count > 0:
            reasons.append(f"Blocks {blocked_count} other task(s)")
            
        # 4. Check Effort (Quick Wins)
        if obj.estimated_hours <= 2:
            reasons.append("Quick Win (< 2 hrs)")
            
        if not reasons:
            return "Standard priority"
            
        return " | ".join(reasons)