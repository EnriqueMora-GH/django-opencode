from rest_framework import serializers
from .models import Assignment, Submission


class AssignmentSerializer(serializers.ModelSerializer):
    subject_name = serializers.SerializerMethodField()

    class Meta:
        model = Assignment
        fields = "__all__"
        read_only_fields = ("id", "created_by", "created_at", "updated_at")

    def get_subject_name(self, obj):
        return obj.subject.name


class AssignmentWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Assignment
        fields = ("subject", "title", "description", "file", "due_date")

    def create(self, validated_data):
        validated_data["created_by"] = self.context["request"].user
        return super().create(validated_data)


class SubmissionSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()
    assignment_title = serializers.SerializerMethodField()

    class Meta:
        model = Submission
        fields = "__all__"
        read_only_fields = ("id", "submitted_at")

    def get_student_name(self, obj):
        return str(obj.student)

    def get_assignment_title(self, obj):
        return obj.assignment.title


class SubmissionWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Submission
        fields = ("assignment", "file", "comment")

    def validate(self, data):
        user = self.context["request"].user
        if data["assignment"].subject.course.enrollments.filter(student=user).exists():
            return data
        raise serializers.ValidationError("No estás inscrito en el curso de esta tarea")
