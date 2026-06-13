from pydantic import BaseModel


class RootResponse(BaseModel):
    name: str
    version: str
    docs: str
    health: str


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
