# core/serializers.py
from rest_framework import serializers
from django.contrib.auth import get_user_model
from core.models import Organization

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    organization_id = serializers.UUIDField(write_only=True)
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'role', 'phone', 'organization_id']

    def create(self, validated_data):
        org_id = validated_data.pop('organization_id')
        organization = Organization.objects.get(organization_id=org_id)
        user = User(**validated_data)
        user.organization = organization
        user.set_password(validated_data['password'])
        user.save()
        return user

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()
