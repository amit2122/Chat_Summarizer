from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from .serializers import ChatInputSerializer, ChatLogSerializer
from .models import ChatLog
from .openai_utils import generate_summary
import logging

logger = logging.getLogger(__name__)

class SummarizeView(APIView):
    def post(self, request):
        try:
            serializer = ChatInputSerializer(data=request.data)
            if not serializer.is_valid():
                return Response({
                    'error': 'Invalid input data',
                    'details': serializer.errors
                }, status=status.HTTP_400_BAD_REQUEST)
            
            chat_data = serializer.validated_data['chat']
            title = serializer.validated_data.get('title', '')
            conversation_type = serializer.validated_data.get('conversation_type', '')
            
            if not title:
                first_message = chat_data[0]['message'] if chat_data else ''
                title = (first_message[:50] + '...') if len(first_message) > 50 else first_message or 'Untitled Conversation'
            
            logger.info(f"Processing summary request for: {title}")
            summary = generate_summary(chat_data)
            
            chat_log = ChatLog.objects.create(
                title=title,
                chat_data=chat_data,
                summary=summary,
                conversation_type=conversation_type
            )
            
            response_data = {
                'summary': summary,
                'title': chat_log.title,
                'conversation_type': chat_log.conversation_type,
                'created_at': chat_log.created_at,
                'message_count': chat_log.get_message_count(),
                'participant_count': chat_log.get_participant_count(),
                'id': chat_log.id
            }
            
            logger.info(f"Summary created successfully (ID: {chat_log.id})")
            return Response(response_data, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            logger.error(f"Summarization error: {str(e)}")
            return Response({
                'error': 'Processing failed',
                'message': 'Unable to generate summary at this time'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class ChatHistoryView(APIView):
    def get(self, request):
        try:
            chat_logs = ChatLog.objects.all()
            
            paginator = PageNumberPagination()
            paginator.page_size = 10
            paginated_logs = paginator.paginate_queryset(chat_logs, request)
            
            serializer = ChatLogSerializer(paginated_logs, many=True)
            return paginator.get_paginated_response(serializer.data)
            
        except Exception as e:
            logger.error(f"History retrieval error: {str(e)}")
            return Response({
                'error': 'Unable to retrieve history',
                'message': 'Please try again later'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

