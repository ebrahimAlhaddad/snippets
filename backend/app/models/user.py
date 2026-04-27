from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class UserAttribute(BaseModel):
    Name: str
    Value: str

class ResponseMetadata(BaseModel):
    RequestId: Optional[str]
    HTTPStatusCode: Optional[int]
    HTTPHeaders: Optional[Dict[str, Any]]
    RetryAttempts: Optional[int]

class CognitoUser(BaseModel):
    ### implementation sanitized for privacy ###

    class Config:
        extra = "allow"
