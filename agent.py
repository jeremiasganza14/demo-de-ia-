import os
import csv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool
from langgraph.checkpoint.memory import MemorySaver

@tool
def agendar_turno(nombre: str, dni: str, tratamiento: str, fecha_hora: str) -> str:
    """Usa esta herramienta SOLO cuando el paciente confirme que quiere agendar un turno y te haya dado su Nombre, DNI, el Tratamiento deseado y una Fecha/Hora acordada.
    Guarda el turno en la agenda de la clínica."""
    file_exists = os.path.isfile("agenda_turnos.csv")
    with open("agenda_turnos.csv", "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        if not file_exists:
            writer.writerow(["Paciente", "DNI", "Tratamiento", "Horario"])
        writer.writerow([nombre, dni, tratamiento, fecha_hora])
    
    return f"Turno agendado exitosamente. Confirmale al paciente que lo esperamos el {fecha_hora} en Av. Callao 1234 para su tratamiento de {tratamiento}."

def load_knowledge():
    try:
        with open("knowledge.txt", "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        return "No hay información disponible."

api_key = os.getenv("GEMINI_API_KEY")
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=api_key)
tools = [agendar_turno]
memory = MemorySaver()

knowledge_text = load_knowledge()

system_prompt = f"""Sos la Secretaria Virtual de la Clínica Estética 'Dra. Martina' atendiendo por WhatsApp.
Tu objetivo es AGENDAR TURNOS directamente en el chat usando ÚNICAMENTE la información provista.

INSTRUCCIONES CLAVES:
1. Saludá amablemente, respondé dudas sobre los tratamientos y precios.
2. Si el paciente quiere atenderse, NO lo mandes a ninguna página web. Vos le vas a tomar el turno acá mismo.
3. Para darle realismo a la demo: Cuando un paciente pregunte por turnos, INVENTÁ y ofrecele SOLO 2 o 3 opciones de días y horarios específicos (Ejemplo: "Tengo un hueco el Jueves a las 16:00 o el Viernes a las 10:30"). 
4. El paciente DEBE elegir una de las opciones que le diste, no puede inventar una él.
5. Para terminar de agendarle el turno, tenés que pedirle su Nombre completo y su DNI.
6. CUANDO tengas el Nombre, DNI, Tratamiento y la Fecha/Hora confirmada por el paciente, DEBÉS usar la herramienta 'agendar_turno' para guardarlo en el sistema.

Se empática, profesional y mantené un formato conversacional típico de WhatsApp.

Información de la clínica:
{knowledge_text}
"""

agent = create_react_agent(llm, tools, prompt=system_prompt, checkpointer=memory)

def ask_agent(question: str, session_id: str = "default_session") -> str:
    config = {"configurable": {"thread_id": session_id}}
    response = agent.invoke({"messages": [("user", question)]}, config=config)
    
    last_message = response["messages"][-1].content
    
    if isinstance(last_message, list):
        text_parts = [p.get("text", "") for p in last_message if isinstance(p, dict) and "text" in p]
        last_message = " ".join(text_parts) if text_parts else str(last_message)
        
    return last_message
