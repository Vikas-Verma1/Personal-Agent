import httpx
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from database import UserToken
from config import settings

async def refresh_google_token(db: Session, user_token: UserToken) -> str:
    """Checks expiration state and silently renews access keys."""
    if user_token.google_expires_at and user_token.google_expires_at > datetime.utcnow():
        return user_token.google_access_token

    token_url = "https://oauth2.googleapis.com/token"
    data = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "client_secret": settings.GOOGLE_CLIENT_SECRET,
        "refresh_token": user_token.google_refresh_token,
        "grant_type": "refresh_token",
    }
    
    async with httpx.AsyncClient() as client:
        res = await client.post(token_url, data=data)
        if res.status_code != 200:
            return user_token.google_access_token
        
        tokens = res.json()
        user_token.google_access_token = tokens.get("access_token")
        user_token.google_expires_at = datetime.utcnow() + timedelta(seconds=tokens.get("expires_in", 3600))
        db.commit()
        return user_token.google_access_token

async def fetch_calendar_events(user_id: str, db: Session) -> dict:
    """Fetches up to 10 upcoming events from the primary calendar."""
    user_token = db.query(UserToken).filter(UserToken.user_id == user_id).first()
    if not user_token or not user_token.google_access_token:
        return {"error": "Google account connection required."}
    
    access_token = await refresh_google_token(db, user_token)
    time_min = datetime.utcnow().isoformat() + "Z"
    url = f"https://www.googleapis.com/calendar/v3/calendars/primary/events?timeMin={time_min}&maxResults=10&singleEvents=true&orderBy=startTime"
    headers = {"Authorization": f"Bearer {access_token}"}
    
    async with httpx.AsyncClient() as client:
        res = await client.get(url, headers=headers)
        if res.status_code != 200:
            return {"error": "Failed to pull calendar context."}
        
        events = res.json().get("items", [])
        return {
            "events": [
                {"summary": e.get("summary"), "start": e.get("start", {}).get("dateTime"), "end": e.get("end", {}).get("dateTime")}
                for e in events
            ]
        }

async def fetch_notion_tasks(status: str = "Incomplete") -> dict:
    """Queries target database schema filtering for matching status rows."""
    url = f"https://api.notion.com/v1/databases/{settings.NOTION_DATABASE_ID}/query"
    headers = {
        "Authorization": f"Bearer {settings.NOTION_INTEGRATION_TOKEN}",
        "Notion-Version": "2022-06-28",
        "Content-Type": "application/json"
    }
    # Dynamic status property layout matching standard task workspace rules
    payload = {
        "filter": {
            "property": "Status",
            "select": {
                "equals": status
            }
        }
    }
    
    async with httpx.AsyncClient() as client:
        res = await client.post(url, headers=headers, json=payload)
        if res.status_code != 200:
            return {"error": f"Failed to retrieve items from Notion: {res.text}"}
            
        results = res.json().get("results", [])
        tasks = []
        for page in results:
            properties = page.get("properties", {})
            title_list = properties.get("Name", {}).get("title", [])
            title = title_list[0].get("text", {}).get("content", "Untitled") if title_list else "Untitled"
            tasks.append({"id": page.get("id"), "title": title, "status": status})
            
        return {"tasks": tasks}