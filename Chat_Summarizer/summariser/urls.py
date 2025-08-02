from django.urls import path
from .views import SummarizeView, ChatHistoryView

urlpatterns = [
    path('summarize/', SummarizeView.as_view(), name='summarize'),
    path('history/', ChatHistoryView.as_view(), name='chat_history'),
]