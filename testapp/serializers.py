from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Todo

class TodoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Todo
        fields = ['id', 'title', 'done']

    def validate_title(self, value):
        """
        Check that the title is not empty or whitespace-only.
        """
        if not value.strip():
            raise serializers.ValidationError("Title cannot be empty or whitespace-only.")
        return value