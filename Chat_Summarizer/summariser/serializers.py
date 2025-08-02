from rest_framework import serializers
from .models import ChatLog

class ChatMessageSerializer(serializers.Serializer):
    role = serializers.CharField()
    message = serializers.CharField()

class ChatInputSerializer(serializers.Serializer):
    chat = serializers.ListField(child=ChatMessageSerializer())
    title = serializers.CharField(required=False, max_length=200)
    conversation_type = serializers.CharField(required=False, max_length=50)

class ChatOutputSerializer(serializers.Serializer):
    summary = serializers.CharField()
    title = serializers.CharField()
    conversation_type = serializers.CharField()
    created_at = serializers.DateTimeField()
    message_count = serializers.IntegerField()
    participant_count = serializers.IntegerField()

class ChatLogSerializer(serializers.ModelSerializer):
    message_count = serializers.SerializerMethodField()
    participant_count = serializers.SerializerMethodField()
    
    class Meta:
        model = ChatLog
        fields = [
            'id', 'title', 'summary', 'conversation_type', 
            'created_at', 'updated_at', 'message_count', 'participant_count'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_message_count(self, obj):
        return obj.get_message_count()
    
    def get_participant_count(self, obj):
        return obj.get_participant_count()