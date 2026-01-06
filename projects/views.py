from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from projects.models import Project
from core.models import AuditLog
from projects.serializers import ProjectSerializer
from core.permissions import IsAdminOrReadOnly
from django.utils import timezone

class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        # Filter projects by the organization of the logged-in user
        return Project.objects.filter(organization=self.request.user.organization)

    def perform_create(self, serializer):
        project = serializer.save(
            organization=self.request.user.organization,
            created_by=self.request.user
        )

        # Audit log
        AuditLog.objects.create(
            organization=self.request.user.organization,
            user=self.request.user,
            action='create',
            model_name='Project',
            object_id=project.id,
            changes={},
            ip_address=self.request.META.get('REMOTE_ADDR'),
            timestamp=timezone.now()
        )

    def perform_update(self, serializer):
        old_data = ProjectSerializer(self.get_object()).data
        project = serializer.save()

        # Audit log with old/new changes
        AuditLog.objects.create(
            organization=self.request.user.organization,
            user=self.request.user,
            action='update',
            model_name='Project',
            object_id=project.id,
            changes={"old": old_data, "new": ProjectSerializer(project).data},
            ip_address=self.request.META.get('REMOTE_ADDR'),
            timestamp=timezone.now()
        )

    def perform_destroy(self, instance):
        old_data = ProjectSerializer(instance).data
        instance.delete()

        # Audit log
        AuditLog.objects.create(
            organization=self.request.user.organization,
            user=self.request.user,
            action='delete',
            model_name='Project',
            object_id=old_data['id'],
            changes={"old": old_data, "new": None},
            ip_address=self.request.META.get('REMOTE_ADDR'),
            timestamp=timezone.now()
        )

    @action(detail=True, methods=['get'])
    def stats(self, request, pk=None):
        """
        Return task counts by status for this project.
        """
        from core.models import Task  # Task model
        project = self.get_object()
        stats = Task.objects.filter(project=project, is_active=True).values('status').order_by('status')
        result = {}
        for stat in stats:
            result[stat['status']] = Task.objects.filter(project=project, status=stat['status'], is_active=True).count()
        return Response(result)
