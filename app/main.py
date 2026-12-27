from fastapi import FastAPI
from app.routes import router
app = FastAPI(
    title="TaskFlow API",
    description="API REST de gestion de tâches",
    version="1.0.0",
)


@app.get("/")
def root():
    return {"message": "Welcome to TaskFlow"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
app.include_router(router)