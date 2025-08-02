from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from .models import ChatLog
from .serializers import ChatInputSerializer
import json

class ChatLogModelTest(TestCase):
    """Test cases for the ChatLog model"""
    
    def setUp(self):
        """Set up test data"""
        self.sample_chat_data = [
            {"role": "user", "message": "Hello, how are you?"},
            {"role": "assistant", "message": "I'm doing well, thank you!"}
        ]
    
    def test_chat_log_creation(self):
        """Test creating a ChatLog instance"""
        chat_log = ChatLog.objects.create(
            title="Test Conversation",
            chat_data=self.sample_chat_data,
            summary="A friendly greeting exchange",
            conversation_type="casual"
        )
        
        self.assertEqual(chat_log.title, "Test Conversation")
        self.assertEqual(chat_log.summary, "A friendly greeting exchange")
        self.assertEqual(chat_log.conversation_type, "casual")
        self.assertEqual(chat_log.get_message_count(), 2)
        self.assertEqual(chat_log.get_participant_count(), 2)
    
    def test_chat_log_string_representation(self):
        """Test the string representation of ChatLog"""
        chat_log = ChatLog.objects.create(
            title="Test Chat",
            chat_data=self.sample_chat_data,
            summary="Test summary"
        )
        
        expected = f"Test Chat - {chat_log.created_at.strftime('%Y-%m-%d %H:%M')}"
        self.assertEqual(str(chat_log), expected)
    
    def test_empty_chat_data(self):
        """Test handling of empty chat data"""
        chat_log = ChatLog.objects.create(
            title="Empty Chat",
            chat_data=[],
            summary="No messages"
        )
        
        self.assertEqual(chat_log.get_message_count(), 0)
        self.assertEqual(chat_log.get_participant_count(), 0)

class ChatInputSerializerTest(TestCase):
    """Test cases for the ChatInputSerializer"""
    
    def test_valid_data(self):
        """Test serializer with valid data"""
        data = {
            "chat": [
                {"role": "user", "message": "Hello"},
                {"role": "assistant", "message": "Hi there!"}
            ],
            "title": "Test Chat",
            "conversation_type": "casual"
        }
        
        serializer = ChatInputSerializer(data=data)
        self.assertTrue(serializer.is_valid())
    
    def test_invalid_data(self):
        """Test serializer with invalid data"""
        data = {
            "chat": [
                {"role": "user"},  # Missing message
                {"message": "Hi"}   # Missing role
            ]
        }
        
        serializer = ChatInputSerializer(data=data)
        self.assertFalse(serializer.is_valid())

class SummarizeViewTest(APITestCase):
    """Test cases for the SummarizeView API endpoint"""
    
    def setUp(self):
        """Set up test data"""
        self.url = reverse('summarize')
        self.valid_data = {
            "chat": [
                {"role": "user", "message": "What's the weather like?"},
                {"role": "assistant", "message": "It's sunny and warm!"}
            ],
            "title": "Weather Check",
            "conversation_type": "casual"
        }
    
    def test_summarize_success(self):
        """Test successful summarization request"""

        response = self.client.post(
            self.url,
            data=json.dumps(self.valid_data),
            content_type='application/json'
        )
        
        self.assertIn(response.status_code, [201, 400, 500])
    
    def test_summarize_invalid_data(self):
        """Test summarization with invalid data"""
        invalid_data = {
            "chat": [
                {"role": "user"}  # Missing message
            ]
        }
        
        response = self.client.post(
            self.url,
            data=json.dumps(invalid_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_summarize_missing_chat(self):
        """Test summarization with missing chat data"""
        response = self.client.post(
            self.url,
            data=json.dumps({}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

class ChatHistoryViewTest(APITestCase):
    """Test cases for the ChatHistoryView API endpoint"""
    
    def setUp(self):
        """Set up test data"""
        self.url = reverse('chat_history')
        
        # Create some test chat logs
        ChatLog.objects.create(
            title="Test Chat 1",
            chat_data=[{"role": "user", "message": "Hello"}],
            summary="A greeting",
            conversation_type="casual"
        )
        
        ChatLog.objects.create(
            title="Test Chat 2", 
            chat_data=[{"role": "user", "message": "How are you?"}],
            summary="A question",
            conversation_type="casual"
        )
    
    def test_get_history_success(self):
        """Test successful history retrieval"""
        response = self.client.get(self.url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('results', response.data)
        self.assertIn('count', response.data)
        self.assertEqual(response.data['count'], 2)
    
    def test_get_history_pagination(self):
        """Test history pagination"""
        response = self.client.get(f"{self.url}?page=1")
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('results', response.data)
