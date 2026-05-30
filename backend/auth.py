from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
import httpx
from datetime import datetime, timedelta
from database import get_db, UserToken
from config import settings

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.get("/google")
def google_login():
    """Redirects the user to Google's OAuth consent screen."""
    scope = "https://www.googleapis.com/auth/calendar.readonly https://www.googleapis.com/auth/gmail.readonly"
    auth_url = (
        f"https://accounts.google.com/o/oauth2/v2/auth?"
        f"client_id={settings.GOOGLE_CLIENT_ID}&"
        f"redirect_uri={settings.GOOGLE_REDIRECT_URI}&"
        f"response_type=code&scope={scope}&"
        f"access_type=offline&prompt=consent"
    )
    return RedirectResponse(auth_url)

@router.get("/google/callback")
async def google_callback(code: str, db: Session = Depends(get_db)):
    """Exchanges code for credentials and securely saves/updates tokens."""
    token_url = "https://oauth2.googleapis.com/token"
    data = {
        "code": code,
        "client_id": settings.GOOGLE_CLIENT_ID,
        "client_secret": settings.GOOGLE_CLIENT_SECRET,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "grant_type": "authorization_code",
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.post(token_url, data=data)
        if response.status_code != 200:
            raise HTTPException(status_code=400, detail="Failed to fetch tokens from Google")
        
        tokens = response.json()
        
    expires_in = tokens.get("expires_in", 3600)
    expires_at = datetime.utcnow() + timedelta(seconds=expires_in)
    
    # Static dummy user context for development workspace single-user control
    user_id = "default_user" 
    
    user_token = db.query(UserToken).filter(UserToken.user_id == user_id).first()
    if not user_token:
        user_token = UserToken(user_id=user_id)
        db.add(user_token)
        
    user_token.google_access_token = tokens.get("access_token")
    if tokens.get("refresh_token"):
        user_token.google_refresh_token = tokens.get("refresh_token")
    user_token.google_expires_at = expires_at
    
    db.commit()
    return RedirectResponse(url="http://localhost:5173/dashboard?status=success")