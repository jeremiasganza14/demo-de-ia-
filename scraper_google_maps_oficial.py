import requests
import csv
import time

# ¡MAÑANA TENÉS QUE PONER TU API KEY ACÁ!
# Podés sacarla gratis en: https://console.cloud.google.com/
GOOGLE_PLACES_API_KEY = "TU_API_KEY_ACA"

INDUSTRIAS = {
    "Inmobiliaria": "inmobiliaria en España",
    "Clinica Estetica": "clinica estetica en España",
    "Concesionaria": "concesionaria de autos en España"
}

MENSAJES = {
    "Inmobiliaria": "Hola equipo, vi sus propiedades publicadas. Soy desarrollador de IA y armé un Asistente Virtual que pre-califica a los interesados por WhatsApp. Si les interesa ver una demo funcionando, avísenme. ¡Saludos!",
    "Clinica Estetica": "Hola, me encanta la clínica. Soy desarrollador de IA y armé un Agente Recepcionista que responde precios de tratamientos y agenda turnos automáticamente por WhatsApp 24/7. ¿Les interesa probar la demo?",
    "Concesionaria": "Hola equipo. Armé un Asistente de IA para agencias que perfila a los clientes de madrugada y les agenda un Test Drive directo por WhatsApp. Si les interesa ver cómo se vería en su negocio, avísenme y les paso una demo."
}

def buscar_en_google_maps():
    print("Iniciando conexión con Google Maps API...")
    resultados = []

    for rubro, query in INDUSTRIAS.items():
        print(f"Buscando 100 resultados de: {query}...")
        url = f"https://maps.googleapis.com/maps/api/place/textsearch/json?query={query}&key={GOOGLE_PLACES_API_KEY}"
        
        # Hacemos la primera búsqueda
        response = requests.get(url).json()
        
        if "error_message" in response:
            print("ERROR DE API KEY:", response["error_message"])
            return

        places = response.get("results", [])
        
        # Procesamos los resultados
        for place in places[:100]: # Limitamos para no gastar de más
            place_id = place["place_id"]
            
            # Buscamos el teléfono (requiere otra llamada a la API)
            details_url = f"https://maps.googleapis.com/maps/api/place/details/json?place_id={place_id}&fields=name,formatted_phone_number,website,url&key={GOOGLE_PLACES_API_KEY}"
            details = requests.get(details_url).json().get("result", {})
            
            resultados.append({
                "Nombre": details.get("name", place.get("name")),
                "Rubro": rubro,
                "Link Maps": details.get("url", f"https://www.google.com/maps/place/?q=place_id:{place_id}"),
                "Web": details.get("website", "No tiene"),
                "Teléfono/WhatsApp": details.get("formatted_phone_number", "No público"),
                "Mensaje a Enviar": MENSAJES[rubro]
            })
            time.sleep(0.5) # Pausa por seguridad

    # Guardar Excel
    with open('leads_reales_google_maps.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=["Nombre", "Rubro", "Link Maps", "Web", "Teléfono/WhatsApp", "Mensaje a Enviar"])
        writer.writeheader()
        writer.writerows(resultados)
    
    print("¡Terminado! Archivo guardado con todos los contactos.")

if __name__ == "__main__":
    buscar_en_google_maps()
