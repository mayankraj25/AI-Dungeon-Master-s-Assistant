from sqlalchemy.orm import Session
from . import models, schemas
from . util import get_password_hash   

def get_user_by_username(db: Session, username: str):  
    return db.query(models.User).filter(models.User.username == username).first()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = get_password_hash(user.password)
    db_user = models.User(username=user.username, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_campaigns_by_user(db: Session, user_id: int):
    return db.query(models.Campaign).filter(models.Campaign.owner_id == user_id).all()  

def create_campaign(db: Session, campaign: schemas.CampaignCreate, user_id: int):
    db_campaign = models.Campaign(**campaign.dict(), owner_id=user_id)  
    db.add(db_campaign)
    db.commit()
    db.refresh(db_campaign)
    return db_campaign

def get_item_by_id(db: Session, model, item_id: int, user_id: int):
    return db.query(model).join(models.Campaign).filter(
        model.id == item_id,
        models.Campaign.owner_id == user_id
    ).first()

def create_npc(db: Session, npc: schemas.NPCCreate, campaign_id: int):
    db_npc = models.NPC(**npc.dict(), campaign_id=campaign_id)
    db.add(db_npc)
    db.commit()
    db.refresh(db_npc)
    return db_npc

def create_location(db: Session, location: schemas.LocationCreate, campaign_id: int):
    db_loc = models.Location(**location.dict(), campaign_id=campaign_id)
    db.add(db_loc)
    db.commit()
    db.refresh(db_loc)
    return db_loc

def create_lore(db: Session, lore: schemas.LoreCreate, campaign_id: int):
    db_lore = models.Lore(**lore.dict(), campaign_id=campaign_id)
    db.add(db_lore)
    db.commit()
    db.refresh(db_lore)
    return db_lore