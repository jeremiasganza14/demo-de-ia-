import os
import csv
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()
import agent

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str
    session_id: str = "default_session"

@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
    if not os.getenv("GEMINI_API_KEY"):
        raise HTTPException(status_code=500, detail="Falta configurar la GEMINI_API_KEY")
    
    try:
        reply = agent.ask_agent(request.message, request.session_id)
        if not isinstance(reply, str):
            reply = str(reply)
        return {"reply": reply}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/clear-orders")
async def clear_orders():
    if os.path.isfile("agenda_turnos.csv"):
        with open("agenda_turnos.csv", "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["Paciente", "DNI", "Tratamiento", "Horario"])
    return {"status": "cleared"}

@app.get("/api/orders")
async def get_orders():
    orders = []
    if os.path.isfile("agenda_turnos.csv"):
        with open("agenda_turnos.csv", "r", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                orders.append(row)
    return {"orders": orders}

# Rutas estáticas
@app.get("/")
async def serve_index(): return FileResponse("index.html")

@app.get("/styles.css")
async def serve_styles(): return FileResponse("styles.css")

@app.get("/script.js")
async def serve_script(): return FileResponse("script.js")
