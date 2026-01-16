"""
VoiceBot Module
Handles the logical flow of voice interactions:
User Voice (Frontend) -> Text (STT) -> Validation -> Logic -> Response -> Audio (TTS)

This module focuses on the backend processing steps:
1. Text Validation
2. Phase 1 Integration (LocalChatbot)
3. Response Formatting for TTS
"""

from typing import Tuple, Optional, Dict, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VoiceBot:
    """
    Manages the voice interaction workflow.
    Ensures voice input is validated and processed correctly via Phase 1 logic.
    """
    
    def __init__(self, chatbot):
        """
        Initialize with an instance of the Phase 1 LocalChatbot.
        
        Args:
            chatbot: Instance of src.chatbot.LocalChatbot
        """
        self.chatbot = chatbot

    def validate_text(self, text: str, max_length: int = 2000) -> Optional[str]:
        """
        Validate and sanitize recognized text from STT.
        
        Args:
            text: Raw text from Speech-to-Text
            max_length: Maximum allowed characters
            
        Returns:
            Cleaned text or None if invalid
        """
        if text is None:
            return None
            
        cleaned = text.strip()
        
        # Filter out empty or extremely short likely-noise inputs
        if not cleaned or len(cleaned) < 1:
            return None
            
        if len(cleaned) > max_length:
            return cleaned[:max_length]
            
        return cleaned

    def process_voice_input(self, stt_text: str) -> Dict[str, Any]:
        """
        Execute the Voice Bot Workflow:
        STT Text -> Validation -> Phase 1 Logic -> Text Response
        
        Args:
            stt_text: The text received from Speech-to-Text
            
        Returns:
            Dictionary containing:
            - success: bool
            - response_text: str (for TTS)
            - should_exit: bool
            - error: str (optional)
        """
        logger.info(f"Processing voice input: {stt_text}")
        
        # 1. Text Validation
        validated_text = self.validate_text(stt_text)
        
        if not validated_text:
            return {
                "success": False,
                "response_text": "I didn't catch that. Could you please say it again?",
                "should_exit": False,
                "error": "Validation failed or empty input"
            }

        try:
            # 2. Phase 1 Logic (Delegate to Chatbot)
            # This ensures we strictly follow Phase 1 logic without modification
            response_text, should_exit = self.chatbot.get_response(validated_text)
            
            # 3. Return result for Text-to-Speech (TTS)
            return {
                "success": True,
                "response_text": response_text,
                "should_exit": should_exit,
                "error": None
            }
            
        except Exception as e:
            logger.error(f"Error in voice processing: {e}")
            return {
                "success": False,
                "response_text": "I encountered an error processing your request.",
                "should_exit": False,
                "error": str(e)
            }
