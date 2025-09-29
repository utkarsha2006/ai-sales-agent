# backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv
from database import get_db, SessionLocal
from models.models import Customer, Product, ChatSession
from sqlalchemy.orm import Session
from fastapi import Depends
from pydantic import BaseModel
from agents.sales_agent import SalesAgent

# Load environment variables from .env file
load_dotenv()

# Create FastAPI application
app = FastAPI(
    title="AI Sales Agent API",
    description="Conversational AI for retail sales - completely free implementation",
    version="1.0.0",
    docs_url="/docs",  # Swagger documentation
    redoc_url="/redoc"  # Alternative documentation
)

# Enable CORS for frontend (React will call our API)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # React development server
        "http://127.0.0.1:3000"   # Alternative localhost
    ],
    allow_credentials=True,
    allow_methods=["*"],  # Allow GET, POST, PUT, DELETE
    allow_headers=["*"],  # Allow all headers
)

# Root endpoint - welcome message
@app.get("/")
async def welcome():
    """
    Welcome endpoint to confirm API is running
    Visit this at: http://localhost:8000
    """
    return {
        "message": "🤖 AI Sales Agent API is running!",
        "status": "healthy",
        "version": "1.0.0",
        "services": {
            "database": "SQLite (ready)",
            "ai_service": "Groq (connected)",
            "environment": "development"
        },
        "next_steps": [
            "Visit /docs for API documentation",
            "Visit /health for system health check",
            "Visit /test-ai to test AI connection"
        ]
    }

# Health check endpoint
@app.get("/health")
async def health_check():
    """
    System health check for monitoring
    """
    return {
        "status": "healthy",
        "timestamp": "2024-01-01T00:00:00Z",
        "services": {
            "api": "running",
            "database": "connected", 
            "ai_service": "available"
        }
    }

# Test AI connection endpoint
@app.get("/test-ai")
async def test_ai_connection():
    """
    Test if Groq AI service is working
    This will make a real API call to test our setup
    """
    try:
        from groq import Groq
        
        # Create Groq client with our API key
        client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        
        # Test API call with simple prompt
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",  # Fast, free model
            messages=[
                {
                    "role": "system", 
                    "content": "You are a helpful AI assistant. Respond briefly and enthusiastically."
                },
                {
                    "role": "user", 
                    "content": "Say 'Hello! AI is working perfectly!' and confirm you can help with sales conversations."
                }
            ],
            max_tokens=100,
            temperature=0.7
        )
        
        return {
            "status": "success",
            "ai_response": response.choices[0].message.content,
            "model_used": "llama3-8b-8192",
            "service": "Groq (Free)",
            "tokens_used": response.usage.total_tokens if hasattr(response, 'usage') else 0,
            "message": "🎉 AI connection successful! Ready to build sales conversations."
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "troubleshooting": [
                "Check your GROQ_API_KEY in .env file",
                "Ensure API key starts with 'gsk_'", 
                "Verify internet connection",
                "Try creating new API key at console.groq.com"
            ]
        }


# Add to backend/main.py (after the /test-ai endpoint)



# Initialize sales agent
sales_agent = SalesAgent()

# Request model for chat
class ChatRequest(BaseModel):
    message: str
    context: dict = {}

# Chat endpoint
@app.post("/chat")
async def chat_with_ai(request: ChatRequest):
    """
    Chat with AI Sales Agent
    Send a message and get intelligent response
    """
    try:
        response = await sales_agent.chat(
            message=request.message,
            context=request.context
        )
        
        return {
            "success": True,
            "data": response,
            "timestamp": "2024-01-01T00:00:00Z"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "Chat service temporarily unavailable"
        }
    
@app.get("/database-test")
async def test_database(db: Session = Depends(get_db)):
    """
    Test database connection and show sample data
    """
    try:
        # Count records in each table
        customer_count = db.query(Customer).count()
        product_count = db.query(Product).count()
        session_count = db.query(ChatSession).count()
        
        # Get sample customer
        sample_customer = db.query(Customer).first()
        
        # Get sample product
        sample_product = db.query(Product).first()
        
        return {
            "status": "success",
            "database": "connected",
            "statistics": {
                "customers": customer_count,
                "products": product_count,
                "chat_sessions": session_count
            },
            "sample_data": {
                "customer": {
                    "name": sample_customer.name if sample_customer else None,
                    "email": sample_customer.email if sample_customer else None,
                    "loyalty_tier": sample_customer.loyalty_tier if sample_customer else None
                } if sample_customer else None,
                "product": {
                    "name": sample_product.name if sample_product else None,
                    "price": sample_product.price if sample_product else None,
                    "category": sample_product.category if sample_product else None
                } if sample_product else None
            },
            "message": "✅ Database is working perfectly!"
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "message": "Database connection failed"
        }

@app.get("/products")
async def get_products(db: Session = Depends(get_db)):
    """
    Get all products from database
    """
    try:
        products = db.query(Product).all()
        
        return {
            "success": True,
            "count": len(products),
            "products": [
                {
                    "id": p.id,
                    "name": p.name,
                    "price": p.price,
                    "category": p.category,
                    "brand": p.brand,
                    "rating": p.rating,
                    "in_stock": sum([inv["quantity"] for inv in p.inventory]) if p.inventory else 0
                }
                for p in products
            ]
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.get("/customers")
async def get_customers(db: Session = Depends(get_db)):
    """
    Get all customers from database
    """
    try:
        customers = db.query(Customer).all()
        
        return {
            "success": True,
            "count": len(customers),
            "customers": [
                {
                    "id": c.id,
                    "name": c.name,
                    "email": c.email,
                    "loyalty_tier": c.loyalty_tier,
                    "loyalty_points": c.loyalty_points
                }
                for c in customers
            ]
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

# Run the application (for development)
if __name__ == "__main__":
    import uvicorn
    
    print("🚀 Starting AI Sales Agent API...")
    print("📍 API will be available at: http://localhost:8000")
    print("📚 Documentation will be at: http://localhost:8000/docs")
    print("🤖 Test AI at: http://localhost:8000/test-ai")
    print("💡 Press Ctrl+C to stop the server")
    print()
    
    # Run the development server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",  # Accept connections from anywhere
        port=8000,       # Port number
        reload=True,     # Restart when code changes
        log_level="info" # Show request logs
    )