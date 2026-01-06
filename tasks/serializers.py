from rest_framework import serializers
from .models import Task, TaskComment

class TaskCommentSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = TaskComment
        fields = ['id', 'user', 'comment', 'created_at']

class TaskSerializer(serializers.ModelSerializer):
    assigned_to = serializers.StringRelatedField(read_only=True)
    comments = TaskCommentSerializer(many=True, read_only=True)

    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'project', 'assigned_to', 
            'status', 'priority', 'due_date', 'is_active', 'deleted_at', 'created_at', 'updated_at', 'comments'
        ]
