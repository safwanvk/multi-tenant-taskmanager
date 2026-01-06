from projects.models import Project
from rest_framework import serializers

class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ['id', 'name', 'description', 'organization', 'created_by', 'status', 'created_at', 'updated_at']
        read_only_fields = ['organization', 'created_by', 'created_at', 'updated_at']