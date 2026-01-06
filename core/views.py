from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from django.contrib.auth import authenticate, get_user_model
from rest_framework_simplejwt.tokens import RefreshToken
from core.models import AuditLog
from core.serializers import RegisterSerializer, LoginSerializer
from django.utils import timezone

User = get_user_model()

def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    return x_forwarded_for.split(',')[0] if x_forwarded_for else request.META.get('REMOTE_ADDR')

class RegisterView(APIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()

            # Audit log
            AuditLog.objects.create(
                organization=user.organization,
                user=user,
                action='create',
                model_name='User',
                object_id=user.id,
                changes={},
                ip_address=get_client_ip(request),
                timestamp=timezone.now()
            )
            return Response({"message": "User registered successfully"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        username = serializer.validated_data['username']
        password = serializer.validated_data['password']

        user = authenticate(username=username, password=password)
        if not user:
            return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)

        # Audit log
        AuditLog.objects.create(
            organization=user.organization,
            user=user,
            action='login',
            model_name='User',
            object_id=user.id,
            changes={},
            ip_address=get_client_ip(request),
            timestamp=timezone.now()
        )

        return Response({
            "access": access_token,
            "refresh": str(refresh),
            "username": user.username,
            "role": user.role,
            "organization": user.organization.name
        })

class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user
        token = request.auth
        if token:
            # Optionally blacklist token
            from rest_framework_simplejwt.token_blacklist.models import OutstandingToken
            OutstandingToken.objects.filter(token=token).delete()

        # Audit log
        AuditLog.objects.create(
            organization=user.organization,
            user=user,
            action='logout',
            model_name='User',
            object_id=user.id,
            changes={},
            ip_address=get_client_ip(request),
            timestamp=timezone.now()
        )
        return Response({"message": "Logged out successfully"})
