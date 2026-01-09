from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.models.database import init_db
from app.routers import companies, tickets, webhooks,user,role,permission,role_permission

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()
    print("✅ Database initialized")
    yield
    # Shutdown
    print("👋 Shutting down")

app = FastAPI(
    title="Ticket Management System",
    version="2.0",
    description="Real-time ticket management with webhook support",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Include routers
app.include_router(companies.router)
app.include_router(tickets.router)
app.include_router(webhooks.router)
app.include_router(user.router)
app.include_router(role.router)
app.include_router(permission.router)
app.include_router(role_permission.router)


@app.get("/")
def root():
    return {
        "message": "Ticket Management System API",
        "version": "2.0",
        "docs": "/docs"
    }

@app.get("/health")
def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    from app.core.config import HOST, PORT
    uvicorn.run("app.main:app", host=HOST, port=PORT, reload=True)
