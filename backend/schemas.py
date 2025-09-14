from pydantic import BaseModel
from typing import List, Optional

# --- Base Schemas ---
class NPCBase(BaseModel):
    name: str
    description: str
    personality: str

class LocationBase(BaseModel):
    name: str
    description: str

class LoreBase(BaseModel):
    title: str
    content: str

class CampaignBase(BaseModel):
    name: str
    description: Optional[str] = None

# --- Create Schemas ---
class NPCCreate(NPCBase):
    pass

class LocationCreate(LocationBase):
    pass

class LoreCreate(LoreBase):
    pass

class CampaignCreate(CampaignBase):
    pass

# --- Full Schemas (for reading data) ---
class NPC(NPCBase):
    id: int
    campaign_id: int
    class Config:
        orm_mode = True

class Location(LocationBase):
    id: int
    campaign_id: int
    class Config:
        orm_mode = True

class Lore(LoreBase):
    id: int
    campaign_id: int
    class Config:
        orm_mode = True

class Campaign(CampaignBase):
    id: int
    owner_id: int
    npcs: List[NPC] = []
    locations: List[Location] = []
    lores: List[Lore] = []
    class Config:
        orm_mode = True

# --- User Schemas ---
class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    campaigns: List[Campaign] = []
    class Config:
        orm_mode = True

# --- Token Schema ---
class Token(BaseModel):
    access_token: str
    token_type: str

# --- Generation Schema ---
class GenerationRequest(BaseModel):
    campaign_id: int
    request: str