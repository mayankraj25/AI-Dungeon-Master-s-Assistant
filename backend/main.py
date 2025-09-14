from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta

from . import auth, crud, models, schemas
from .database import SessionLocal, engine, get_db
from utils.generation import create_generation_chain
from . import util  # For password hashing and verification

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# --- Authentication Endpoints ---
@app.post("/users/", response_model=schemas.User)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_username(db, username=user.username)
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    return crud.create_user(db=db, user=user)

@app.post("/token", response_model=schemas.Token)
def login_for_access_token(db: Session = Depends(get_db), form_data: OAuth2PasswordRequestForm = Depends()):
    user = crud.get_user_by_username(db, username=form_data.username)
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

# --- Campaign Management Endpoints ---
@app.post("/campaigns/", response_model=schemas.Campaign)
def create_campaign(campaign: schemas.CampaignCreate, current_user: schemas.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    return crud.create_campaign(db=db, campaign=campaign, owner_id=current_user.id)

@app.get("/campaigns/", response_model=list[schemas.Campaign])
def read_campaigns(current_user: schemas.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    return crud.get_campaigns_by_owner(db=db, owner_id=current_user.id)

# --- World-Building Endpoints (NPCs, Locations, Lore) ---
@app.post("/campaigns/{campaign_id}/npcs/", response_model=schemas.NPC)
def create_npc_for_campaign(campaign_id: int, npc: schemas.NPCCreate, current_user: schemas.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    # Add validation to ensure the user owns the campaign
    return crud.create_npc(db=db, npc=npc, campaign_id=campaign_id)

@app.post("/campaigns/{campaign_id}/locations/", response_model=schemas.Location)
def create_location_for_campaign(campaign_id: int, location: schemas.LocationCreate, current_user: schemas.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    return crud.create_location(db=db, location=location, campaign_id=campaign_id)

@app.post("/campaigns/{campaign_id}/lores/", response_model=schemas.Lore)
def create_lore_for_campaign(campaign_id: int, lore: schemas.LoreCreate, current_user: schemas.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    return crud.create_lore(db=db, lore=lore, campaign_id=campaign_id)

# --- AI Generation Endpoint ---
@app.post("/generate/")
def generate_content(req: schemas.GenerationRequest, current_user: schemas.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    campaign = db.query(models.Campaign).filter(models.Campaign.id == req.campaign_id, models.Campaign.owner_id == current_user.id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found or you do not have access")

    # Aggregate all context from the database for this campaign
    context = f"Campaign Name: {campaign.name}\nDescription: {campaign.description}\n\n"
    context += "--- NPCs ---\n"
    for npc in campaign.npcs:
        context += f"Name: {npc.name}, Personality: {npc.personality}, Description: {npc.description}\n"
    context += "\n--- LOCATIONS ---\n"
    for loc in campaign.locations:
        context += f"Name: {loc.name}, Description: {loc.description}\n"
    context += "\n--- LORE ---\n"
    for lore in campaign.lores:
        context += f"Title: {lore.title}, Content: {lore.content}\n"

    # Create the generation chain and invoke it
    chain = create_generation_chain()
    response = chain.invoke({"context": context, "request": req.request})
    
    return {"response": response}