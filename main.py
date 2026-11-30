import os
import config
import secrets
import config
from pathlib import Path
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from config import APP_NAME, ACCESS_TOKEN, HOST, PORT, DATA_DIR
from assistant import get_ai_reply
from actions import system_status, run_safe_action
from voice import VoiceEngine
from computer import launch_app, open_website, search_workspace, read_workspace_file, create_note, type_into_active_window, workspace_root, APP_ALLOWLIST

app = FastAPI(title=APP_NAME, version="0.1.0")
app.mount("/static", StaticFiles(directory="static"), name="static")
Path(DATA_DIR).mkdir(exist_ok=True)

events = []
voice_engine = None

def record_event(message: str):
    events.append(message)
    del events[:-80]

def require_auth(x_jarvis_token: str | None):
    # Loopback-only development can omit a token. LAN/mobile mode must use a unique secret.
    if HOST in ("127.0.0.1", "localhost") and not x_jarvis_token:
        return
    if ACCESS_TOKEN in ("", "change-this-to-a-long-random-secret"):
        raise HTTPException(status_code=503, detail="Set a unique JARVIS_ACCESS_TOKEN in .env before enabling LAN/mobile access.")
    if not x_jarvis_token or not secrets.compare_digest(x_jarvis_token, ACCESS_TOKEN):
        raise HTTPException(status_code=401, detail="Invalid or missing JARVIS access token.")

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)
    history: list[dict] = Field(default_factory=list)

class ActionRequest(BaseModel):
    action: str

class AppRequest(BaseModel): name: str
class WebsiteRequest(BaseModel): url: str = Field(min_length=8, max_length=2000)
class FileSearchRequest(BaseModel): query: str = Field(min_length=1, max_length=200)
class FileReadRequest(BaseModel): path: str = Field(min_length=1, max_length=500)
class NoteRequest(BaseModel):
    filename: str = Field(min_length=1, max_length=120)
    content: str = Field(min_length=1, max_length=20000)
class TypeTextRequest(BaseModel):
    text: str = Field(min_length=1, max_length=1500)
    confirmed: bool = False

@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.get("/api/status")
def status(x_jarvis_token: str | None = Header(default=None)):
    require_auth(x_jarvis_token)
    return {
        "name": APP_NAME,
        "voice_running": bool(voice_engine and voice_engine.running),
        "ai_configured": config.is_ai_configured(),
        "host": HOST,
        "events": events[-12:],
        "system": system_status(),
    }

@app.post("/api/chat")
def chat(payload: ChatRequest, x_jarvis_token: str | None = Header(default=None)):
    require_auth(x_jarvis_token)
    msg = payload.message.strip()
    low = msg.lower()
    if low in ("help", "what can you do", "commands"):
        reply = ("I can chat using the configured AI model, report system status, launch allowlisted Windows apps, "
                 "open websites, search/read files inside the approved JARVIS workspace, create notes, "
                 "and type text into the active window only after your confirmation. Use the Computer Tools panel.")
    elif low in ("system status", "status"):
        reply = str(system_status())
    elif low in ("open notepad", "launch notepad"):
        reply = run_safe_action("open_notepad")
    elif low in ("open calculator", "launch calculator"):
        reply = run_safe_action("open_calculator")
    elif low in ("open explorer", "open file explorer", "launch file explorer"):
        reply = run_safe_action("open_explorer")
    else:
        try:
            reply = get_ai_reply(msg, payload.history)
        except Exception as exc:
            reply = f"AI request failed: {exc}"
    record_event(f"You: {msg[:180]}")
    record_event(f"JARVIS: {reply[:240]}")
    return {"reply": reply}

@app.post("/api/action")
def action(payload: ActionRequest, x_jarvis_token: str | None = Header(default=None)):
    require_auth(x_jarvis_token)
    result = run_safe_action(payload.action)
    record_event(f"Action: {payload.action} — {result}")
    return {"result": result}

@app.post("/api/voice/start")
def voice_start(x_jarvis_token: str | None = Header(default=None)):
    global voice_engine
    require_auth(x_jarvis_token)
    if voice_engine is None:
        def handle_voice(text: str):
            record_event(text)
            if text.startswith("["):
                return
            try:
                low = text.strip().lower()
                if low.startswith("open website "):
                    answer = open_website(text.strip()[13:].strip())
                elif low.startswith("open ") and low[5:] in APP_ALLOWLIST:
                    answer = launch_app(low[5:])
                else:
                    answer = get_ai_reply(text)
                record_event(f"JARVIS: {answer[:240]}")
                voice_engine.speak(answer)
            except Exception as exc:
                record_event(f"[VOICE_ERROR] {exc}")
        voice_engine = VoiceEngine(handle_voice)
    voice_engine.start()
    return {"result": "Wake-word listener started. Say Hey JARVIS."}

@app.post("/api/voice/stop")
def voice_stop(x_jarvis_token: str | None = Header(default=None)):
    require_auth(x_jarvis_token)
    if voice_engine:
        voice_engine.stop()
    return {"result": "Wake-word listener stopping."}


@app.get("/api/computer/workspace")
def computer_workspace(x_jarvis_token: str | None = Header(default=None)):
    require_auth(x_jarvis_token)
    return {"workspace": str(workspace_root()), "policy": "File access is restricted to this folder."}

@app.post("/api/computer/launch")
def computer_launch(payload: AppRequest, x_jarvis_token: str | None = Header(default=None)):
    require_auth(x_jarvis_token); result=launch_app(payload.name); record_event(result); return {"result": result}

@app.post("/api/computer/open-website")
def computer_open_website(payload: WebsiteRequest, x_jarvis_token: str | None = Header(default=None)):
    require_auth(x_jarvis_token); result=open_website(payload.url); record_event(result); return {"result": result}

@app.post("/api/computer/search-files")
def computer_search_files(payload: FileSearchRequest, x_jarvis_token: str | None = Header(default=None)):
    require_auth(x_jarvis_token); results=search_workspace(payload.query); record_event(f"File search: {payload.query}"); return {"results": results}

@app.post("/api/computer/read-file")
def computer_read_file(payload: FileReadRequest, x_jarvis_token: str | None = Header(default=None)):
    require_auth(x_jarvis_token); content=read_workspace_file(payload.path); record_event(f"Read file: {payload.path}"); return {"content": content}

@app.post("/api/computer/create-note")
def computer_create_note(payload: NoteRequest, x_jarvis_token: str | None = Header(default=None)):
    require_auth(x_jarvis_token); result=create_note(payload.filename, payload.content); record_event(result); return {"result": result}

@app.post("/api/computer/type-text")
def computer_type_text(payload: TypeTextRequest, x_jarvis_token: str | None = Header(default=None)):
    require_auth(x_jarvis_token); result=type_into_active_window(payload.text, payload.confirmed); record_event(result); return {"result": result}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=HOST, port=PORT)
