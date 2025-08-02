from django.contrib import admin
from .models import ChatLog

@admin.register(ChatLog)
class ChatLogAdmin(admin.ModelAdmin):
    list_display = ('title', 'conversation_type', 'created_at', 'message_count', 'participant_count')
    list_filter = ('conversation_type', 'created_at')
    search_fields = ('title', 'summary', 'conversation_type')
    readonly_fields = ('created_at', 'updated_at', 'message_count', 'participant_count')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'conversation_type')
        }),
        ('Content', {
            'fields': ('chat_data', 'summary')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at', 'message_count', 'participant_count'),
            'classes': ('collapse',)
        }),
    )
    
    def message_count(self, obj):
        return obj.get_message_count()
    message_count.short_description = 'Messages'
    
    def participant_count(self, obj):
        return obj.get_participant_count()
    participant_count.short_description = 'Participants'
