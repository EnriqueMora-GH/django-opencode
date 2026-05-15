from rest_framework import serializers
from .models import Course, Subject, Enrollment


class SubjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subject
        fields = "__all__"
        read_only_fields = ("id", "created_at")


class CourseListSerializer(serializers.ModelSerializer):
    professors_count = serializers.SerializerMethodField()
    students_count = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = ("id", "name", "code", "description", "professors_count", "students_count", "created_at")

    def get_professors_count(self, obj):
        return obj.professors.count()

    def get_students_count(self, obj):
        return obj.students.count()


class CourseDetailSerializer(serializers.ModelSerializer):
    subjects = SubjectSerializer(many=True, read_only=True)
    professors = serializers.StringRelatedField(many=True, read_only=True)

    class Meta:
        model = Course
        fields = "__all__"
        read_only_fields = ("id", "created_by", "created_at", "updated_at")


class CourseWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ("name", "code", "description")

    def create(self, validated_data):
        validated_data["created_by"] = self.context["request"].user
        return super().create(validated_data)


class EnrollmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Enrollment
        fields = "__all__"
        read_only_fields = ("id", "enrolled_at")
