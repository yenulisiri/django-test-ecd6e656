from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Todo

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_todo_creation(self):
        todo = Todo.objects.create(title="Test Todo")
        self.assertEqual(str(todo), "Test Todo")
        self.assertFalse(todo.done)  # Default value should be False
    
    def test_title_cannot_be_empty(self):
        with self.assertRaises(ValidationError):
            todo = Todo(title="")
            todo.full_clean()

    def test_title_cannot_be_whitespace(self):
        with self.assertRaises(ValidationError):
            todo = Todo(title="   ")
            todo.full_clean()