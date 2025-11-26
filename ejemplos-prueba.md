# Ejemplos de Prueba para Presupuestos

## URL del Servicio
```
http://localhost:8000/
```

**Nota**: Para usar un servidor remoto, configura la variable de entorno `API_URL` o actualiza las URLs en este archivo.

## Formas de Probar

### 1. Desde el Navegador (Swagger UI)
1. Abre: `http://localhost:8000/docs`
2. Busca el endpoint `POST /api/presupuesto`
3. Haz clic en "Try it out"
4. Pega uno de los ejemplos de texto abajo
5. Haz clic en "Execute"

### 2. Desde PowerShell (curl.exe)

```powershell
# Ejemplo 1: Landing Page Simple
curl.exe -X POST "http://localhost:8000/api/presupuesto" `
  -H "Content-Type: application/json" `
  -d '{\"texto\": \"Necesito una landing page simple de 3 páginas con formulario de contacto y diseño moderno\"}'

# Ejemplo 2: E-commerce Básico
curl.exe -X POST "http://localhost:8000/api/presupuesto" `
  -H "Content-Type: application/json" `
  -d '{\"texto\": \"Quiero un e-commerce con 30 productos, carrito de compras, integración con MercadoPago y panel de administración básico\"}'

# Ejemplo 3: Sitio Corporativo
curl.exe -X POST "http://localhost:8000/api/presupuesto" `
  -H "Content-Type: application/json" `
  -d '{\"texto\": \"Necesito un sitio web corporativo con 8 páginas, blog integrado, formularios de contacto y diseño premium\"}'

# Ejemplo 4: Blog Personal
curl.exe -X POST "http://localhost:8000/api/presupuesto" `
  -H "Content-Type: application/json" `
  -d '{\"texto\": \"Quiero un blog personal con sistema de categorías, comentarios y diseño minimalista\"}'

# Ejemplo 5: E-commerce Completo
curl.exe -X POST "http://localhost:8000/api/presupuesto" `
  -H "Content-Type: application/json" `
  -d '{\"texto\": \"Necesito un e-commerce completo con más de 100 productos, múltiples métodos de pago, sistema de cupones, panel de administración avanzado, integración con WhatsApp y diseño premium\"}'

# Ejemplo 6: Landing Page Premium
curl.exe -X POST "http://localhost:8000/api/presupuesto" `
  -H "Content-Type: application/json" `
  -d '{\"texto\": \"Quiero una landing page premium de una sola página con animaciones, integración con redes sociales, chat en vivo y diseño exclusivo\"}'

# Ejemplo 7: Portal de Noticias
curl.exe -X POST "http://localhost:8000/api/presupuesto" `
  -H "Content-Type: application/json" `
  -d '{\"texto\": \"Necesito un portal de noticias con sistema de categorías, búsqueda avanzada, comentarios, suscripciones y panel de administración para publicar artículos\"}'

# Ejemplo 8: Tienda Online con Múltiples Funcionalidades
curl.exe -X POST "http://localhost:8000/api/presupuesto" `
  -H "Content-Type: application/json" `
  -d '{\"texto\": \"Quiero una tienda online con 50 productos, carrito de compras, múltiples métodos de pago, sistema de envíos, área de clientes, wishlist y diseño responsive\"}'
```

## Ejemplos de Textos para Probar

### Presupuesto 1: Landing Page Simple
```
Necesito una landing page simple de 3 páginas con formulario de contacto y diseño moderno
```

### Presupuesto 2: E-commerce Básico
```
Quiero un e-commerce con 30 productos, carrito de compras, integración con MercadoPago y panel de administración básico
```

### Presupuesto 3: Sitio Corporativo
```
Necesito un sitio web corporativo con 8 páginas, blog integrado, formularios de contacto y diseño premium
```

### Presupuesto 4: Blog Personal
```
Quiero un blog personal con sistema de categorías, comentarios y diseño minimalista
```

### Presupuesto 5: E-commerce Completo
```
Necesito un e-commerce completo con más de 100 productos, múltiples métodos de pago, sistema de cupones, panel de administración avanzado, integración con WhatsApp y diseño premium
```

### Presupuesto 6: Landing Page Premium
```
Quiero una landing page premium de una sola página con animaciones, integración con redes sociales, chat en vivo y diseño exclusivo
```

### Presupuesto 7: Portal de Noticias
```
Necesito un portal de noticias con sistema de categorías, búsqueda avanzada, comentarios, suscripciones y panel de administración para publicar artículos
```

### Presupuesto 8: Tienda Online Completa
```
Quiero una tienda online con 50 productos, carrito de compras, múltiples métodos de pago, sistema de envíos, área de clientes, wishlist y diseño responsive
```

### Presupuesto 9: Sitio de Servicios
```
Necesito un sitio web para mi empresa de servicios con 6 páginas, galería de trabajos, formulario de cotización, chat en vivo y diseño profesional
```

### Presupuesto 10: Marketplace Básico
```
Quiero crear un marketplace donde los vendedores puedan publicar productos, con sistema de pagos, comisiones y panel de administración
```

## Estructura de Respuesta Esperada

Cada respuesta debería incluir:
- `texto_transcrito`: El texto que enviaste
- `presupuesto`: Objeto con precio_total, moneda y desglose
- `texto_descriptivo`: Descripción detallada del presupuesto
- `caracteristicas_detectadas`: Páginas, funcionalidades, integraciones, etc.

## Notas

- Los precios están en USD
- Los presupuestos son estimaciones basadas en el mercado latinoamericano
- El modelo analiza automáticamente las características mencionadas
- Puedes combinar múltiples funcionalidades en un solo texto

