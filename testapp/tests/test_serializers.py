from django.test import TestCase
from rest_framework.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Todo
from testapp.serializers import TodoSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.todo_data = {'title': 'Test Todo', 'done': False}
        self.todo = Todo.objects.create(title='Existing Todo', done=True)  #Create instance for detail view tests

    def test_serializer_valid_data(self):
        serializer = TodoSerializer(data=self.todo_data)
        self.assertTrue(serializer.is_valid())
        self.assertEqual(serializer.validated_data['title'], 'Test Todo')
        self.assertEqual(serializer.validated_data['done'], False)

    def test_serializer_invalid_data_empty_title(self):
        invalid_data = {'title': '', 'done': False}
        serializer = TodoSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('title', serializer.errors)

    def test_serializer_invalid_data_whitespace_title(self):
        invalid_data = {'title': '   ', 'done': False}
        serializer = TodoSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('title', serializer.errors)

    def test_serializer_validate_title_valid(self):
        serializer = TodoSerializer()
        validated_title = serializer.validate_title("Valid Title")
        self.assertEqual(validated_title, "Valid Title")

    def test_serializer_validate_title_empty(self):
        serializer = TodoSerializer()
        with self.assertRaises(ValidationError) as context:
            serializer.validate_title("")
        self.assertEqual(str(context.exception), "Title cannot be empty or whitespace-only.")

    def test_serializer_validate_title_whitespace(self):
        serializer = TodoSerializer()
        with self.assertRaises(ValidationError) as context:
            serializer.validate_title("   ")
        self.assertEqual(str(context.exception), "Title cannot be empty or whitespace-only.")