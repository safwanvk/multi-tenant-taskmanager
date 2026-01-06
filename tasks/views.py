from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import Task, TaskComment
from .serializers import TaskSerializer, TaskCommentSerializer
from core.models import User
from projects.models import Project
from core.permissions import IsOwnerOrAdmin
from django.db.models import Q
from rest_framework.permissions import IsAuthenticated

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
