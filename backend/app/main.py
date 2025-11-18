from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.endpoints import (
    auth, users, accounts, inbox, assets,
    workflows, analytics, reports, teams
)
from app.core.config import settings

app = FastAPI(
    title="Multi-Account Management System",
    description="Manage multiple brand/client accounts from a single dashboard",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(accounts.router, prefix="/api/accounts", tags=["Accounts"])
app.include_router(teams.router, prefix="/api/teams", tags=["Teams"])
app.include_router(inbox.router, prefix="/api/inbox", tags=["Inbox"])
app.include_router(assets.router, prefix="/api/assets", tags=["Assets"])
app.include_router(workflows.router, prefix="/api/workflows", tags=["Workflows"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics"])
app.include_router(reports.router, prefix="/api/reports", tags=["Reports"])

@app.get("/")
def root():
    return {"message": "Multi-Account Management System API", "version": "1.0.0"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
