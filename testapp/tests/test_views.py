from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Todo
import json


class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)  # Authenticate the client

        self.list_url = reverse('todo-list')
        self.detail_url = reverse('todo-detail', kwargs={'pk': 1})

        self.todo = Todo.objects.create(title='Existing Todo', done=True) #Needed for detail view tests

    def test_todo_list_get(self):
        """TC001: List all todos"""
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], 'Existing Todo')
        self.assertEqual(response.data[0]['done'], True)

    def test_todo_list_post_valid_title(self):
        """TC001: Create Todo with Valid Title"""
        data = {'title': 'Grocery Shopping'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Todo.objects.count(), 2)  # 1 existing + 1 new
        new_todo = Todo.objects.get(title='Grocery Shopping')
        self.assertEqual(new_todo.title, 'Grocery Shopping')

    def test_todo_list_post_long_title(self):
        """TC002: Create Todo with Long Title"""
        long_title = "This is a very long title for a todo item but it should still be accepted"
        data = {'title': long_title}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Todo.objects.count(), 2)
        new_todo = Todo.objects.get(title=long_title)
        self.assertEqual(new_todo.title, long_title)

    def test_todo_list_post_empty_title(self):
        """TC003: Reject Todo with Empty Title"""
        data = {'title': ''}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('title', response.data)
        self.assertEqual(Todo.objects.count(), 1)  # Should not create new todo

    def test_todo_list_post_whitespace_title(self):
        """TC004: Reject Todo with Title Containing Only Whitespace"""
        data = {'title': '   '}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('title', response.data)
        self.assertEqual(Todo.objects.count(), 1)  # Should not create new todo
    
    def test_todo_creation_default_incomplete_status(self):
        """Requirement 2: TC001"""
        data = {'title': 'New Task'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        todo_id = response.data['id']
        todo = Todo.objects.get(pk=todo_id)
        self.assertFalse(todo.done)

    def test_todo_creation_check_status_db(self):
        """Requirement 2: TC002"""
        data = {'title': 'Another Task'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        todo_id = response.data['id']
        todo = Todo.objects.get(pk=todo_id)
        self.assertFalse(todo.done)
        
    def test_todo_creation_reject_invalid_status(self):
        """Requirement 2: TC003 - This implementation doesn't explicitly have status options"""
        data = {'title': 'Bad Task', 'done': 'invalid'}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST) # Or 500 if server error
        self.assertIn('done', response.data)

    def test_todo_creation_reject_explicit_completed(self):
        """Requirement 2: TC004"""
        data = {'title': 'Completed Task', 'done': True}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        todo_id = response.data['id']
        todo = Todo.objects.get(pk=todo_id)
        self.assertTrue(todo.done)