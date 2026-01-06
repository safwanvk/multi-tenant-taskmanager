from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import Task, TaskComment
from .serializers import TaskSerializer, TaskCommentSerializer
from core.models import User, AuditLog
from projects.models import Project
from core.permissions import IsOwnerOrAdmin, IsAdminUser
from django.db.models import Q
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count
from django.http import HttpResponse
from .tasks import export_audit_logs_task

class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), IsOwnerOrAdmin()]
        elif self.action in ['create', 'assign']:
            return [IsAuthenticated()]
        else:
            return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        qs = Task.objects.filter(is_active=True)
        if user.role == 'admin' and self.request.get_port() == 9000:
            return qs
        return qs.filter(Q(assigned_to=user) | Q(project__organization=user.organization)).distinct()

    def perform_destroy(self, instance):
        instance.soft_delete()  # Soft delete

    @action(detail=True, methods=['post'])
    def assign(self, request, pk=None):
        task = self.get_object()
        user_id = request.data.get('user_id')
        user = User.objects.get(id=user_id)
        task.assigned_to = user
        task.save()
        return Response({'status': f'Task assigned to {user.username}'})

    @action(detail=True, methods=['post'])
    def comments(self, request, pk=None):
        task = self.get_object()
        comment = TaskComment.objects.create(
            task=task,
            user=request.user,
            comment=request.data.get('comment')
        )
        return Response(TaskCommentSerializer(comment).data)

    @action(detail=False, methods=['get'])
    def my_tasks(self, request):
        user = request.user
        tasks = Task.objects.filter(assigned_to=user, is_active=True)
        serializer = self.get_serializer(tasks, many=True)
        return Response(serializer.data)

class AnalyticsViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['get'])
    def dashboard(self, request):
        user = request.user
        # Filter projects and tasks by organization if not main admin
        if user.role == 'admin' and request.get_port() == 9000:
            projects = Project.objects.all()
            tasks = Task.objects.filter(is_active=True)
        else:
            projects = Project.objects.filter(organization=user.organization)
            tasks = Task.objects.filter(is_active=True, project__organization=user.organization)

        # Total projects
        total_projects = projects.count()

        # Tasks by status
        task_status_counts = tasks.values('status').annotate(count=Count('id'))
        status_data = {item['status']: item['count'] for item in task_status_counts}

        # Overdue tasks
        now = timezone.now().date()
        overdue_tasks = tasks.filter(due_date__lt=now).count()

        return Response({
            "total_projects": total_projects,
            "tasks_by_status": status_data,
            "overdue_tasks": overdue_tasks
        })

    @action(detail=False, methods=['get'])
    def user_productivity(self, request):
        user = request.user
        if user.role == 'admin' and request.get_port() == 9000:
            users = User.objects.all()
            tasks = Task.objects.filter(is_active=True)
        else:
            users = User.objects.filter(organization=user.organization)
            tasks = Task.objects.filter(is_active=True, project__organization=user.organization)

        data = []
        for u in users:
            completed_tasks = tasks.filter(assigned_to=u, status='done').count()
            data.append({
                "user": u.username,
                "tasks_completed": completed_tasks
            })
        return Response(data)

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated, IsAdminUser])
    def audit_logs(self, request):
        user = request.user
        if request.get_port() == 9000:
            logs = AuditLog.objects.all().order_by('-timestamp')
        else:
            logs = AuditLog.objects.filter(organization=user.organization).order_by('-timestamp')

        serialized = [
            {
                "organization": log.organization.name,
                "user": log.user.username,
                "action": log.action,
                "model": log.model_name,
                "object_id": log.object_id,
                "changes": log.changes,
                "ip_address": log.ip_address,
                "timestamp": log.timestamp
            } for log in logs
        ]
        return Response(serialized)

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated, IsAdminUser])
    def export_audit_logs(self, request):
        user = request.user
        org_id = user.organization.id if user.role != 'admin' else None
        filename = f"audit_logs_{timezone.now().strftime('%Y%m%d_%H%M%S')}.csv"

        # Trigger Celery task
        task = export_audit_logs_task.delay(user.id, org_id, filename)
        return Response({
            "message": "Audit log export started",
            "task_id": task.id,
            "note": "Check /api/tasks/export-status/ or download link once completed."
        })
