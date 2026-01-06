from rest_framework.routers import DefaultRouter
from .views import TaskViewSet, AnalyticsViewSet

router = DefaultRouter()
router.register(r'tasks', TaskViewSet, basename='tasks')
router.register(r'analytics', AnalyticsViewSet, basename='analytics')
urlpatterns = router.urls