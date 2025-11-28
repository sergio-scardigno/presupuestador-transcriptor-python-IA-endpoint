import requests
import json
import time
import sys
import io
import os

# Configurar salida UTF-8 para Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# URL del servicio (por defecto localhost, se puede cambiar con variable de entorno)
BASE_URL = os.getenv("API_URL", "http://localhost:8000")
API_ACCESS_TOKEN = os.getenv("API_ACCESS_TOKEN")

def probar_health_check():
    """Prueba el endpoint de health check"""
    print("=" * 60)
    print("Probando Health Check...")
    print("=" * 60)
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=10)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        print("[OK] Health check OK\n")
        return True
    except Exception as e:
        print(f"[ERROR] Error en health check: {e}\n")
        return False

def probar_presupuesto(texto: str, nombre: str):
    """Prueba el endpoint de presupuesto con un texto dado"""
    print("=" * 60)
    print(f"Probando: {nombre}")
    print("=" * 60)
    print(f"Texto: {texto}")
    print()
    
    try:
        payload = {"texto": texto}
        headers = {"Content-Type": "application/json"}
        if API_ACCESS_TOKEN:
            headers["x-api-key"] = API_ACCESS_TOKEN

        response = requests.post(
            f"{BASE_URL}/api/presupuesto",
            json=payload,
            headers=headers,
            timeout=630  # 10.5 minutos (600s de Gemini + 30s de margen)
        )
        
        if response.status_code == 200:
            data = response.json()
            
            print("[OK] Presupuesto generado exitosamente")
            print()
            print(f"Precio Total: ${data['presupuesto']['precio_total']} {data['presupuesto']['moneda']}")
            print(f"Páginas: {data['caracteristicas_detectadas'].get('paginas', 'N/A')}")
            print(f"Tipo de Sitio: {data['caracteristicas_detectadas'].get('tipo_sitio', 'N/A')}")
            precio_tipo = data['caracteristicas_detectadas'].get('precio_tipo_sitio')
            if precio_tipo is not None:
                print(f"Precio referencial del tipo de sitio: ${precio_tipo} USD")
            print()
            print("Desglose:")
            for item in data['presupuesto']['desglose']:
                print(f"  - {item['item']}: ${item['precio']} USD")
                print(f"    {item['descripcion']}")
            print()
            print("Texto Descriptivo:")
            texto_desc = data.get('texto_descriptivo', '')
            if texto_desc:
                print(f"  {texto_desc[:200]}...")
            print()
            print("Características Detectadas:")
            print(f"  {json.dumps(data['caracteristicas_detectadas'], indent=2, ensure_ascii=False)}")
            print()
            return True
        else:
            print(f"[ERROR] Error: Status Code {response.status_code}")
            print(f"Response: {response.text}")
            print()
            return False
            
    except requests.exceptions.Timeout:
        print("[ERROR] Timeout esperando respuesta del servidor")
        print()
        return False
    except requests.exceptions.RequestException as e:
        print(f"[ERROR] Error de conexión: {e}")
        print()
        return False
    except Exception as e:
        print(f"[ERROR] Error inesperado: {e}")
        print()
        return False

def main():
    """Función principal para probar múltiples presupuestos"""
    
    # Primero probar health check
    if not probar_health_check():
        print("El servicio no está disponible. Abortando pruebas.")
        return
    
    # Ejemplos de presupuestos para probar
    ejemplos = [
        {
            "nombre": "Landing Page Simple",
            "texto": "Necesito una landing page simple de 3 páginas con formulario de contacto y diseño moderno"
        },
        {
            "nombre": "E-commerce Básico",
            "texto": "Quiero un e-commerce con 30 productos, carrito de compras, integración con MercadoPago y panel de administración básico"
        },
        {
            "nombre": "Sitio Corporativo",
            "texto": "Necesito un sitio web corporativo con 8 páginas, blog integrado, formularios de contacto y diseño premium"
        },
        {
            "nombre": "Blog Personal",
            "texto": "Quiero un blog personal con sistema de categorías, comentarios y diseño minimalista"
        },
        {
            "nombre": "E-commerce Completo",
            "texto": "Necesito un e-commerce completo con más de 100 productos, múltiples métodos de pago, sistema de cupones, panel de administración avanzado, integración con WhatsApp y diseño premium"
        },
        {
            "nombre": "Landing Page Premium",
            "texto": "Quiero una landing page premium de una sola página con animaciones, integración con redes sociales, chat en vivo y diseño exclusivo"
        },
        {
            "nombre": "Portal de Noticias",
            "texto": "Necesito un portal de noticias con sistema de categorías, búsqueda avanzada, comentarios, suscripciones y panel de administración para publicar artículos"
        },
        {
            "nombre": "Tienda Online Completa",
            "texto": "Quiero una tienda online con 50 productos, carrito de compras, múltiples métodos de pago, sistema de envíos, área de clientes, wishlist y diseño responsive"
        }
    ]
    
    print("\n" + "=" * 60)
    print("INICIANDO PRUEBAS DE PRESUPUESTOS")
    print("=" * 60)
    print()
    
    resultados = []
    for ejemplo in ejemplos:
        resultado = probar_presupuesto(ejemplo["texto"], ejemplo["nombre"])
        resultados.append((ejemplo["nombre"], resultado))
        
        # Esperar un poco entre requests para no sobrecargar el servidor
        time.sleep(5)
    
    # Resumen
    print("=" * 60)
    print("RESUMEN DE PRUEBAS")
    print("=" * 60)
    exitosos = sum(1 for _, resultado in resultados if resultado)
    total = len(resultados)
    print(f"Exitosos: {exitosos}/{total}")
    print()
    for nombre, resultado in resultados:
        estado = "[OK]" if resultado else "[ERROR]"
        print(f"{estado} {nombre}")

if __name__ == "__main__":
    main()

