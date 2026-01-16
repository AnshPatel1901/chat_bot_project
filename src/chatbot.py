"""
Core Chatbot Module
Handles conversation logic, history management, and Ollama LLM integration
"""

import requests
import json
from typing import List, Dict, Optional
from datetime import datetime


class ConversationHistory:
    """Manages chat history for context-aware conversations"""
    
    def __init__(self, max_history: int = 10):
        self.messages: List[Dict[str, str]] = []
        self.max_history = max_history
    
    def add_message(self, role: str, content: str) -> None:
        """Add a message to history (user or assistant)"""
        self.messages.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
        # Keep only recent messages
        if len(self.messages) > self.max_history:
            self.messages.pop(0)
    
    def get_context(self) -> List[Dict[str, str]]:
        """Return message history for LLM context (without timestamps)"""
        return [{"role": m["role"], "content": m["content"]} for m in self.messages]
    
    def clear(self) -> None:
        """Clear conversation history"""
        self.messages = []
    
    def __str__(self) -> str:
        return f"History: {len(self.messages)} messages"


class LocalChatbot:
    """Local chatbot using Ollama/Llama3 LLM"""
    
    def __init__(
        self,
        model_name: str = "llama3",
        ollama_url: str = "http://localhost:11434",
        system_prompt: Optional[str] = None
    ):
        """
        Initialize the chatbot
        
        Args:
            model_name: Name of the model (e.g., 'llama3', 'mistral')
            ollama_url: URL of Ollama server
            system_prompt: Custom system prompt for the chatbot personality
        """
        self.model_name = model_name
        self.ollama_url = ollama_url
        self.history = ConversationHistory()
        
        # Default friendly personality
        self.system_prompt = system_prompt or (
            "You are a friendly, helpful, and polite chatbot assistant. "
            "Keep responses concise and clear. Be conversational and warm. "
            "Always be respectful and helpful."
        )
    
    def _normalize_input(self, user_input: str) -> str:
        """Normalize user input: lowercase and strip whitespace"""
        return user_input.lower().strip()
    
    def _check_exit_condition(self, user_input: str) -> bool:
        """Check if user wants to exit the conversation"""
        exit_keywords = ["quit", "bye", "goodbye", "exit", "leave"]
        normalized = self._normalize_input(user_input)
        return any(keyword in normalized for keyword in exit_keywords)
    
    def _send_to_ollama(self, messages: List[Dict[str, str]]) -> str:
        """Send messages to Ollama and get response"""
        try:
            payload = {
                "model": self.model_name,
                "messages": messages,
                "stream": False,
                "temperature": 0.7,
                "keep_alive": "5m",  # Keep model in memory
            }
            
            response = requests.post(
                f"{self.ollama_url}/api/chat",
                json=payload,
                timeout=120  # Increased timeout for complex queries
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("message", {}).get("content", "").strip()
            else:
                return f"Error: Ollama returned status {response.status_code}"
        
        except requests.exceptions.ConnectionError:
            return (
                "❌ Cannot connect to Ollama. Make sure it's running at " 
                f"{self.ollama_url}\nTip: Run 'ollama serve' in terminal"
            )
        except requests.exceptions.Timeout:
            return (
                "⏱️ Request timed out. The model is taking too long to respond.\n"
                "This might happen with complex queries or slower models.\n"
                "Try again or switch to a faster model (e.g., 'mistral')"
            )
        except Exception as e:
            return f"Error communicating with Ollama: {str(e)}"
    
    def get_response(self, user_input: str) -> tuple[str, bool]:
        """
        Get chatbot response to user input
        
        Returns:
            Tuple of (response_text, should_exit)
        """
        # Check exit condition
        should_exit = self._check_exit_condition(user_input)
        
        if should_exit:
            return "Goodbye! Thanks for chatting with me. 👋", True
        
        # Normalize input
        normalized_input = self._normalize_input(user_input)
        
        # Add user message to history
        self.history.add_message("user", normalized_input)
        
        # Prepare messages with system prompt
        messages = [
            {"role": "system", "content": self.system_prompt}
        ] + self.history.get_context()
        
        # Get response from Ollama
        response = self._send_to_ollama(messages)
        
        # Add assistant response to history
        self.history.add_message("assistant", response)
        
        return response, False
    
    def reset_conversation(self) -> None:
        """Reset conversation history"""
        self.history.clear()
    
    def get_conversation_summary(self) -> str:
        """Get a summary of the conversation"""
        total_messages = len(self.history.messages)
        user_messages = sum(1 for m in self.history.messages if m["role"] == "user")
        assistant_messages = total_messages - user_messages
        
        return (
            f"📊 Conversation Summary:\n"
            f"Total messages: {total_messages}\n"
            f"Your messages: {user_messages}\n"
            f"Assistant responses: {assistant_messages}"
        )
    
    def check_ollama_connection(self) -> bool:
        """Check if Ollama is accessible"""
        try:
            response = requests.get(
                f"{self.ollama_url}/api/tags",
                timeout=5
            )
            return response.status_code == 200
        except:
            return False


# Simple test function
if __name__ == "__main__":
    # Create chatbot instance
    bot = LocalChatbot(model_name="llama3")
    
    print("🤖 Local Chatbot Started!")
    print("Type 'quit' or 'bye' to exit\n")
    
    # Check connection
    if not bot.check_ollama_connection():
        print("⚠️ Warning: Cannot connect to Ollama at http://localhost:11434")
        print("Make sure Ollama is running: ollama serve\n")
    
    # Main loop
    while True:
        try:
            user_input = input("You: ").strip()
            if not user_input:
                continue
            
            response, should_exit = bot.get_response(user_input)
            print(f"\nBot: {response}\n")
            
            if should_exit:
                print(bot.get_conversation_summary())
                break
        
        except KeyboardInterrupt:
            print("\n\nBot: Goodbye! Thanks for chatting!")
            break
        except Exception as e:
            print(f"Error: {e}")
