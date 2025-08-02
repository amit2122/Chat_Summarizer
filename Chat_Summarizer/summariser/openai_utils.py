import openai
import os
import logging
from dotenv import load_dotenv

load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")
logger = logging.getLogger(__name__)

def generate_summary(chat_messages):
    if not chat_messages:
        return "No messages to summarize."
    
    try:
        formatted_chat = format_chat_for_summarization(chat_messages)
        prompt = create_summarization_prompt(formatted_chat)
        
        logger.info(f"Processing conversation with {len(chat_messages)} messages")
        
        client = openai.OpenAI()
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {
                    "role": "system", 
                    "content": "Create concise, natural summaries of conversations. Focus on key topics, main points, and important outcomes. Use a professional yet friendly tone."
                },
                {
                    "role": "user", 
                    "content": prompt
                }
            ],
            max_tokens=500,
            temperature=0.7
        )
        
        summary = response.choices[0].message.content.strip()
        logger.info("Summary generated successfully")
        return summary
        
    except Exception as e:
        logger.error(f"Summary generation failed: {str(e)}")
        raise Exception(f"Unable to generate summary: {str(e)}")

def format_chat_for_summarization(chat_messages):
    formatted_lines = []
    for i, msg in enumerate(chat_messages, 1):
        role = msg.get('role', 'Unknown').capitalize()
        message = msg.get('message', '').strip()
        if message:
            formatted_lines.append(f"{i}. {role}: {message}")
    return "\n".join(formatted_lines)

def create_summarization_prompt(formatted_chat):
    return f"""
Summarize this conversation focusing on the main topics and key points:

{formatted_chat}

Provide a clear, concise summary that captures the essence of the discussion.
"""