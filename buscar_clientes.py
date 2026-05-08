from duckduckgo_search import DDGS
import requests
from bs4 import BeautifulSoup
import re
import csv
import time

# Patrón para encontrar links de WhatsApp
whatsapp_pattern = re.compile(r'wa\.me/([0-9\+]+)|api\.whatsapp\.com/send\?phone=([0-9\+]+)')

def buscar_clientes_espana():
    # Buscamos tiendas en España hechas en Shopify (suelen tener más capital)
    query = 'site:myshopify.com ropa españa "wa.me"'
    print(f"🤖 Iniciando búsqueda segura: '{query}'")
    print("Por favor esperá, estoy escaneando tiendas online de España...\n")
    
    resultados = []
    
    with DDGS() as ddgs:
        try:
            # Buscamos 15 resultados
            results = list(ddgs.text(query, max_results=15))
        except Exception as e:
            print(f"Error al buscar: {e}")
            return
            
        for result in results:
            url = result['href']
            print(f"🔍 Investigando tienda: {url}")
            try:
                headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
                response = requests.get(url, headers=headers, timeout=8)
                soup = BeautifulSoup(response.text, 'html.parser')
                
                whatsapp_links = set()
                
                for a in soup.find_all('a', href=True):
                    href = a['href']
                    match = whatsapp_pattern.search(href)
                    if match:
                        numero = match.group(1) if match.group(1) else match.group(2)
                        # Limpiamos el número
                        numero = numero.replace('+', '').replace(' ', '')
                        whatsapp_links.add(numero)
                
                if whatsapp_links:
                    resultados.append({
                        "Sitio Web": url,
                        "WhatsApp": ", ".join(whatsapp_links)
                    })
                    print(f"   ✅ ¡Número encontrado!: {', '.join(whatsapp_links)}")
                else:
                    print("   ❌ No tienen WhatsApp visible en la página principal.")
                
                time.sleep(1)
                
            except Exception as e:
                print(f"   ⚠️ No se pudo acceder a la web o está protegida contra robots.")

    print("\n------------------------------------------------")
    if resultados:
        filename = 'posibles_clientes_espana.csv'
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['Sitio Web', 'WhatsApp'])
            writer.writeheader()
            writer.writerows(resultados)
        print(f"🎉 ¡Búsqueda terminada! Se guardaron {len(resultados)} tiendas en {filename}.")
    else:
        print("Búsqueda terminada. No se encontraron tiendas públicas en esta tanda.")

if __name__ == "__main__":
    buscar_clientes_espana()
