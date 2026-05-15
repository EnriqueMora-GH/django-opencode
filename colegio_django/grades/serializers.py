from rest_framework import serializers
from .models import Grade


class GradeSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()
    subject_name = serializers.SerializerMethodField()

    class Meta:
        model = Grade
        fields = "__all__"
        read_only_fields = ("id", "created_by", "created_at", "updated_at")

    def get_student_name(self, obj):
        return str(obj.student)

    def get_subject_name(self, obj):
        return obj.subject.name


class GradeWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Grade
        fields = ("student", "subject", "value", "description")

    def create(self, validated_data):
        validated_data["created_by"] = self.context["request"].user
        return super().create(validated_data)
