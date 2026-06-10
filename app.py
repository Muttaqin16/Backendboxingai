from fastapi import FastAPI
from routes.auth import router as auth_router
from routes.user import router as user_router
from routes.history import router as history_router

app = FastAPI(
    title="BoxingAI API",
    description="REST API untuk aplikasi BoxingAI",
    version="1.0.0"
)

# Register routers with prefix
app.include_router(auth_router, prefix="/api/auth", tags=["Auth"])
app.include_router(user_router, prefix="/api/users", tags=["Users"])
app.include_router(history_router, prefix="/api/history", tags=["History"])


@app.get("/", tags=["Root"])
def root():
    return {"message": "Welcome to BoxingAI API"}