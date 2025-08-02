from django.db import models
from django.utils import timezone

class ChatLog(models.Model):
    title = models.CharField(max_length=200, blank=True)
    chat_data = models.JSONField()
    summary = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    conversation_type = models.CharField(max_length=50, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Chat Summary"
        verbose_name_plural = "Chat Summaries"
    
    def __str__(self):
        return f"{self.title or 'Untitled'} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"
    
    def get_participant_count(self):
        if not self.chat_data:
            return 0
        participants = set()
        for message in self.chat_data:
            if isinstance(message, dict) and 'role' in message:
                participants.add(message['role'])
        return len(participants)
    
    def get_message_count(self):
        return len(self.chat_data) if self.chat_data else 0
