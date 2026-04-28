from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import routers
from backend.auth import router as auth_router
from backend.routes import generator, history
from backend.database import init_db

app = FastAPI(title="ProductForge AI Professional", version="2.0.0")

# Startup event to initialize DB
@app.on_event("startup")
async def startup_event():
    await init_db()

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router)
app.include_router(generator.router)
app.include_router(history.router)

# Serve static files
app.mount("/css", StaticFiles(directory="frontend/css"), name="css")
app.mount("/js", StaticFiles(directory="frontend/js"), name="js")

@app.get("/")
async def read_landing():
    return FileResponse("frontend/landing.html")

@app.get("/login")
async def read_login():
    return FileResponse("frontend/login.html")

@app.get("/register")
async def read_register():
    return FileResponse("frontend/register.html")

@app.get("/dashboard")
async def read_dashboard():
    return FileResponse("frontend/dashboard.html")

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "ProductForge AI Pro"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8000)))
