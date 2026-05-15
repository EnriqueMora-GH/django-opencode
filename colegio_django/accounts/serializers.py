from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, Student, Professor, Admin, Role


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(**data)
        if user is None or not user.is_active:
            raise serializers.ValidationError("Credenciales inválidas")
        data["user"] = user
        return data


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email", "first_name", "last_name", "role", "dni", "phone")
        read_only_fields = ("id",)


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    role = serializers.ChoiceField(choices=Role.choices)

    class Meta:
        model = User
        fields = ("username", "email", "password", "first_name", "last_name", "role", "dni", "phone")

    def create(self, validated_data):
        role = validated_data.pop("role")
        password = validated_data.pop("password")
        user = User(**validated_data, role=role)
        user.set_password(password)
        user.save()
        if role == Role.STUDENT:
            Student.objects.create(user=user)
        elif role == Role.PROFESSOR:
            Professor.objects.create(user=user)
        elif role == Role.ADMIN:
            Admin.objects.create(user=user)
        return user
