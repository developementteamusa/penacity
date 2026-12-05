from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Annotated, Literal
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, ConfigDict, EmailStr, Field, HttpUrl, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from starlette.middleware.base import BaseHTTPMiddleware

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_database: str = "penacity"
settings = Settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    client = MongoClient(settings.mongodb_uri, serverSelectionTimeoutMS=5000)
    app.state.db = client[settings.mongodb_database]
    yield
    client.close()

app = FastAPI(title="Penacity Forms API", lifespan=lifespan)

@app.middleware("http")
async def limit_body(request: Request, call_next):
    if request.method == "POST":
        content_type = request.headers.get("content-type", "").split(";")[0]
        if content_type != "application/json":
            from fastapi.responses import JSONResponse
            return JSONResponse({"detail": "JSON required."}, status_code=415)
        if len(await request.body()) > 32768:
            from fastapi.responses import JSONResponse
            return JSONResponse({"detail": "Request too large."}, status_code=413)
    return await call_next(request)

Name = Annotated[str, Field(min_length=1, max_length=100)]
Short = Annotated[str, Field(min_length=1, max_length=254)]

class Submission(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    first_name: Name
    last_name: Name
    email: EmailStr
    phone: Annotated[str, Field(min_length=3, max_length=40)]
    message: Annotated[str, Field(min_length=1, max_length=4000)]
    consent: Literal[True]
    website: Annotated[str, Field(max_length=0)] = ""

class Career(Submission):
    position: Literal["Cybersecurity operations", "Risk & compliance", "Security engineering", "Other"]
    resume_url: HttpUrl | None = None

    @field_validator("resume_url", mode="before")
    @classmethod
    def blank_url(cls, value):
        return value or None

class Contact(Submission):
    organization: Short

class Quote(Contact):
    service: Literal["Managed Detection & Response", "CMMC & NIST Compliance", "Penetration Testing", "Federal Services", "Other / Not sure"]

def save(request: Request, collection: str, data: Submission):
    doc = data.model_dump(mode="json", exclude={"website"})
    doc["created_at"] = datetime.now(timezone.utc)
    try:
        result = request.app.state.db[collection].insert_one(doc)
    except PyMongoError:
        raise HTTPException(503, "Submission service temporarily unavailable. Please try again.")
    return {"success": True, "id": str(result.inserted_id)}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/careers", status_code=201)
def careers(data: Career, request: Request):
    return save(request, "career_applications", data)

@app.post("/api/quote", status_code=201)
def quote(data: Quote, request: Request):
    return save(request, "quote_requests", data)

@app.post("/api/contact", status_code=201)
def contact(data: Contact, request: Request):
    return save(request, "contact_messages", data)
