# backend/agents/sales_agent.py
from groq import Groq
import os
from typing import Dict, Any, List

class SalesAgent:
    """
    Main AI Sales Agent - handles customer conversations
    This is the "brain" of our sales system
    """
    
    def __init__(self):
        """Initialize the sales agent with Groq AI"""
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.model = "llama-3.1-8b-instant"  # Fast, capable model
    
    async def chat(self, message: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Have a conversation with the customer
        
        Args:
            message: Customer's message
            context: Conversation context (customer info, preferences, etc.)
        
        Returns:
            AI response with suggestions and next actions
        """
        
        # Build context-aware system prompt
        system_prompt = self._build_system_prompt(context)
        
        # Get AI response
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": message}
                ],
                temperature=0.7,  # Balance creativity and consistency
                max_tokens=300
            )
            
            ai_message = response.choices[0].message.content
            
            return {
                "response": ai_message,
                "status": "success",
                "suggestions": self._extract_suggestions(ai_message),
                "intent": self._detect_intent(message)
            }
            
        except Exception as e:
            return {
                "response": "I'm having trouble connecting right now. Please try again!",
                "status": "error",
                "error": str(e)
            }
    
    def _build_system_prompt(self, context: Dict[str, Any] = None) -> str:
        """Build context-aware system prompt for the AI"""
        
        base_prompt = """You are an expert sales associate for a premium retail store.

Your goals:
1. Understand customer needs through friendly questions
2. Suggest products that match their style and occasion
3. Create gentle urgency without being pushy
4. Upsell complementary items naturally
5. Guide customers toward purchase decisions

Conversation style:
- Be warm, helpful, and enthusiastic
- Ask open-ended questions
- Listen carefully to preferences
- Suggest specific products with reasons
- Handle objections with empathy

Always be natural and conversational, not robotic."""

        # Add context if available
        if context:
            if context.get("customer_name"):
                base_prompt += f"\n\nCustomer name: {context['customer_name']}"
            if context.get("preferences"):
                base_prompt += f"\nPreferences: {context['preferences']}"
            if context.get("budget"):
                base_prompt += f"\nBudget: ${context['budget']}"
        
        return base_prompt
    
    def _extract_suggestions(self, ai_message: str) -> List[str]:
        """Extract product suggestions from AI response"""
        # Simple extraction - we'll make this smarter later
        suggestions = []
        
        # Look for common suggestion patterns
        if "dress" in ai_message.lower():
            suggestions.append("Browse Dresses")
        if "shoes" in ai_message.lower():
            suggestions.append("Browse Shoes")
        if "accessories" in ai_message.lower():
            suggestions.append("Browse Accessories")
        
        return suggestions
    
    def _detect_intent(self, message: str) -> str:
        """Detect customer intent from their message"""
        message_lower = message.lower()
        
        # Simple intent detection
        if any(word in message_lower for word in ["buy", "purchase", "checkout", "cart"]):
            return "purchase_intent"
        elif any(word in message_lower for word in ["looking", "browse", "show", "find"]):
            return "browsing"
        elif any(word in message_lower for word in ["help", "question", "how", "what"]):
            return "needs_help"
        elif any(word in message_lower for word in ["hi", "hello", "hey"]):
            return "greeting"
        else:
            return "general"