
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router

# Create FastAPI application
app = FastAPI(
    title="AI Marketing Intelligence Assistant",
    description="An AI-powered website SEO auditing application.",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "AI Marketing Intelligence Assistant"
    }
