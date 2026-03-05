# 🚀 Prospector Web IA

> **Automatiza tu pipeline de ventas outbound.** Encuentra negocios locales sin presencia web, enriquece sus datos con IA, genera demostraciones web personalizadas y contacta automatizado — todo desde un panel centralizado.

[![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111+-green?logo=fastapi)](https://fastapi.tiangolo.com)
[![Next.js](https://img.shields.io/badge/Next.js-14.2+-black?logo=next.js)](https://nextjs.org)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.4+-blue?logo=typescript)](https://www.typescriptlang.org)
[![Supabase](https://img.shields.io/badge/Supabase-PostgreSQL-green?logo=supabase)](https://supabase.com)
[![License](https://img.shields.io/badge/License-MIT-red)]()

## 🎯 El Problema

Los pequeños negocios locales (peluquerías, restaurantes, talleres, etc.) **no tienen presencia web profesional**, lo que significa:
- Pierden potenciales clientes en internet
- No aparecen en búsquedas locales
- No pueden ampliar su negocio eficientemente

Los vendedores de soluciones web enfrentan:
- **Búsqueda manual** de prospectos (muy lenta)
- **Recopilación de datos** dispersa y incompleta
- **Creación de demos** personalizada para cada cliente (muy laboriosa)
- **Contacto personalizado** a escala (casi imposible)

## ✨ La Solución

**Prospector Web IA** automatiza **todo el pipeline** desde la prospección hasta el contacto:

```
┌──────────────────────────────────────────────────────────────┐
│  🔍 PROSPECCIÓN                                              │
│  Google Maps → Encuentra 100+ negocios sin web en segundos  │
└──────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────┐
│  🤖 ENRIQUECIMIENTO CON IA                                   │
│  Análisis visual + datos → Prompt estructurado para la demo  │
└──────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────┐
│  🎨 GENERACIÓN DE DEMO                                       │
│  Claude crea HTML personalizado vía GitHub Models           │
└──────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────┐
│  📤 DESPLIEGUE                                               │
│  Sube HTML → Se despliega como URL pública en segundos      │
└──────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────┐
│  📧 CONTACTO AUTOMATIZADO                                    │
│  IA redacta email personalizado + envía con Resend         │
└──────────────────────────────────────────────────────────────┘
```

## 🎁 Características Principales

- **🗂️ Panel Centralizado** — Gestiona todos tus prospectos en una sola interfaz
- **🔄 Flujo Completo** — Desde prospección hasta contacto, sin salir de la app
- **🤖 Enriquecimiento con IA** — Análisis automático de datos y generación de prompts
- **📊 Búsqueda Inteligente** — Integración con Google Maps Places API (Nueva versión)
- **🎨 Demos Personalizadas** — Genera propuestas visuales únicas para cada cliente
- **📧 Emails Automatizados** — IA redacta contactos fríos personalizados
- **☁️ Hospedaje en la Nube** — Supabase + PostgreSQL + Storage público
- **🔐 Seguridad de Datos** — Row Level Security para aislar datos de usuarios
- **⚡ API REST Moderna** — Endpoints bien documentados para extensiones futuras
- **📱 Interfaz Responsive** — Funciona perfectamente en desktop y dispositivos móviles

## 🛠️ Arquitectura Técnica

### Stack Tecnológico

| Capa | Tecnologías |
|------|------------|
| **Frontend** | Next.js 14 (App Router), TypeScript, Tailwind CSS, Supabase JS SDK |
| **Backend** | Python 3.11, FastAPI, Pydantic v2, async/await |
| **Base de Datos** | Supabase (PostgreSQL 15+, RLS, Storage) |
| **IA / LLM** | GitHub Models API con Claude (gpt-4o) |
| **Integraciones** | Google Maps Places API, Resend Email API |
| **Autenticación** | Supabase Auth (JWT) |

### Diagrama de Arquitectura

```
┌─────────────────────────────────────────────────────────────────┐
│                    🌐 FRONTEND (Next.js)                        │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ Dashboard | Búsqueda | Prospecto Detail | Envío Emails  │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              ↕
                      📡 API REST (HTTP/CORS)
                              ↕
┌─────────────────────────────────────────────────────────────────┐
│                  🔧 BACKEND (FastAPI)                           │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │ • Prospecting Service (Google Maps)                    │    │
│  │ • Enrichment Service (IA, Image Analysis)              │    │
│  │ • Web Scraper (Datos adicionales)                      │    │
│  │ • Outreach Service (Email automation)                  │    │
│  └─────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
                              ↕
        ┌─────────────────────┼─────────────────────┐
        ↓                     ↓                     ↓
   📦 Supabase         🗺️ Google Maps        💬 GitHub Models
   (PostgreSQL +       (Places API)          (Claude LLM)
    Auth, Storage)
        +               +                       +
   📤 Resend                                    
   (Email API)
```

## 📋 Requisitos Previos

Antes de comenzar, asegúrate de tener:

- **Node.js** 20+ ([descargar](https://nodejs.org))
- **Python** 3.11+ ([descargar](https://python.org))
- **Git** ([descargar](https://git-scm.com))
- Una **cuenta de Supabase** (gratuita en [supabase.com](https://supabase.com))
- Una **Google Maps API Key** con **Places API (New)** habilitado
- Un **GitHub Personal Access Token** con permiso `models:read` (para GitHub Models)
- Una **cuenta de Resend** con dominio verificado ([resend.com](https://resend.com))

## ⚙️ Instalación y Configuración

### Paso 1: Clonar el Repositorio

```bash
git clone https://github.com/tu-usuario/prospector-web-ia.git
cd prospector-web-ia
```

### Paso 2: Configurar Supabase

1. **Crea un nuevo proyecto** en [supabase.com](https://supabase.com)
2. **Ejecuta el schema:** Ve a SQL Editor y copia el contenido de `supabase/schema.sql`
3. **Crea el bucket de Storage:**
   - Nombre: `demos`
   - Acceso: **Público**
4. **Crea un usuario de prueba** en Authentication → Users
5. **Copia tus claves API:**
   - Ve a Settings → API
   - Copia: URL del proyecto, `anon` key, `service_role` key

### Paso 3: Obtener las API Keys Externas

**Google Maps API Key:**
- Ve a [Google Cloud Console](https://console.cloud.google.com/)
- Habilita **Places API (New)** ⚠️ (no la legacy "Places API")
- Crea una API Key en Credenciales

**GitHub Personal Access Token:**
- Ve a [github.com/settings/tokens](https://github.com/settings/tokens)
- Crea un nuevo token clásico con permiso `models:read`

**Resend API Key:**
- Ve a [resend.com](https://resend.com)
- Crea una API Key
- Verifica un dominio para enviar emails

### Paso 4: Configurar Variables de Entorno — Backend

```bash
cd backend
cp .env.example .env
```

Edita `.env` con tus valores reales:

```env
# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your_anon_key_here
SUPABASE_SERVICE_KEY=your_service_role_key_here

# Google Maps
GOOGLE_MAPS_API_KEY=your_google_maps_key_here

# GitHub Models (para IA)
GITHUB_TOKEN=your_github_token_here
GITHUB_MODEL=gpt-4o

# Resend (Email)
RESEND_API_KEY=your_resend_key_here
FROM_EMAIL=noreply@tu-dominio.com

# CORS
CORS_ORIGINS=http://localhost:3000,https://tu-dominio.com
```

### Paso 5: Configurar Variables de Entorno — Frontend

```bash
cd ../frontend
cp .env.local.example .env.local
```

Edita `.env.local`:

```env
NEXT_PUBLIC_SUPABASE_URL=https://your-project.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_anon_key_here
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Paso 6: Instalar Dependencias

**Backend:**

```bash
cd backend
python -m venv venv

# Windows:
venv\Scripts\activate

# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

**Frontend:**

```bash
cd frontend
npm install
```

## 🚀 Ejecutar en Desarrollo

Abre **dos terminales** y ejecuta:

**Terminal 1 — Backend (http://localhost:8000):**

```bash
cd backend
# Activa el entorno virtual si aún no está activo
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

uvicorn main:app --reload --port 8000
```

**Terminal 2 — Frontend (http://localhost:3000):**

```bash
cd frontend
npm run dev
```

Abre tu navegador en [http://localhost:3000](http://localhost:3000).

## 📖 Guía de Uso Rápida

### 1. **Inicia Sesión**
Usa las credenciales que creaste en Supabase Auth

### 2. **Prospección**
- Introduce un tipo de negocio (ej: "Restaurantes italianos")
- Introduce una ciudad (ej: "Barcelona, España")
- Pulsa "Iniciar Prospección"
- El sistema buscará negocios locales sin web profesional

### 3. **Ver Detalles del Prospecto**
- Haz clic en un prospecto de la tabla
- Verás sus datos de Google Maps, fotos, análisis visual, etc.

### 4. **Generar Prompt con IA**
- En la página del prospecto, pulsa "Generar Prompt con IA"
- El sistema analizará la empresa y creará un prompt detallado para la demo
- Este prompt está listo para copiar-pegar en Claude

### 5. **Crear la Demo**
- Copia el prompt generado
- Pégalo en [Claude.ai](https://claude.ai) o en VS Code con Claude Extension
- Claude generará el código HTML personalizado
- Guarda el archivo como `.html`

### 6. **Subir Demo a la Nube**
- Desde la página del prospecto, pulsa "Subir HTML"
- Selecciona el archivo generado
- Se desplegará automáticamente como URL pública en Supabase Storage

### 7. **Enviar Email de Presentación**
- Pulsa "Enviar Email de Presentación"
- La IA redactará un email personalizado con el link a la demo
- Se enviará automáticamente vía Resend

## 📊 Estructura del Proyecto

```
prospector-web-ia/
├── backend/                      # API REST (FastAPI)
│   ├── main.py                   # Punto de entrada
│   ├── requirements.txt           # Dependencias Python
│   └── app/
│       ├── api/
│       │   └── prospects.py       # Endpoints principales
│       ├── core/
│       │   ├── prospecting_service.py      # Google Maps
│       │   ├── enrichment_service.py       # Análisis con IA
│       │   ├── image_analyzer.py           # Análisis de fotos
│       │   ├── outreach_service.py         # Emails automatizados
│       │   └── web_scraper_advanced.py     # Web scraping
│       ├── models/
│       │   └── prospect.py        # Modelos Pydantic
│       ├── config.py              # Configuración
│       └── dependencies.py         # Inyección de dependencias
│
├── frontend/                     # Interfaz (Next.js)
│   ├── package.json              # Dependencias Node
│   ├── tailwind.config.ts         # Configuración de estilos
│   ├── tsconfig.json              # Configuración de TypeScript
│   └── src/
│       ├── app/
│       │   ├── page.tsx           # Home
│       │   ├── layout.tsx         # Layout global
│       │   ├── dashboard/         # Panel de prospectos
│       │   └── login/             # Autenticación
│       ├── lib/
│       │   ├── api-client.ts      # Cliente HTTP
│       │   └── supabase/          # Cliente Supabase
│       └── types/
│           └── prospect.ts        # Tipos TypeScript
│
├── supabase/
│   └── schema.sql                 # Schema de base de datos
│
└── README.md                      # Este archivo
```

## 🔗 API Endpoints

### Health Check
```
GET /health
```
Verifica si el backend está funcionando.

### Prospección
```
POST /api/v1/prospecting/start
Authorization: Bearer <jwt_token>

Body:
{
  "business_type": "Restaurantes",
  "city": "Madrid, España"
}
```

### Prospectos
```
GET /api/v1/prospects
Authorization: Bearer <jwt_token>
```

```
GET /api/v1/prospects/{id}
Authorization: Bearer <jwt_token>
```

```
DELETE /api/v1/prospects/{id}
Authorization: Bearer <jwt_token>
```

### Enriquecimiento
```
POST /api/v1/prospects/{id}/generate-prompt
Authorization: Bearer <jwt_token>
```

### Demo HTML
```
POST /api/v1/prospects/{id}/upload-html
Authorization: Bearer <jwt_token>
Content-Type: multipart/form-data

Form:
- demo_html: <archivo .html>
```

### Contacto
```
POST /api/v1/prospects/{id}/send-email
Authorization: Bearer <jwt_token>
```

## 📊 Estados del Prospecto

El sistema gestiona el ciclo de vida de cada prospecto a través de estados:

| Estado | Descripción | Acciones Disponibles |
|--------|-------------|---------------------|
| `new` | Recién encontrado, sin procesar | Generar Prompt |
| `enriching` | IA analizando datos del negocio | — (en curso) |
| `prompt_generated` | Prompt de demo listo | Subir HTML |
| `demo_uploaded` | Demo desplegada y accesible | Enviar Email |
| `contacted` | Email de presentación enviado | Ver historial |
| `error` | Error en el proceso (ver mensaje) | Reintentar |

## 🔐 Seguridad y Privacidad

- **Row Level Security (RLS):** Cada usuario solo ve sus propios prospectos en PostgreSQL
- **JWT Tokens:** Autenticación segura con Supabase Auth
- **Validación de Entrada:** Pydantic v2 valida todos los datos del API
- **CORS Configurado:** Solo orígenes permitidos pueden acceder al backend
- **Secrets Seguros:** Variables de entorno sensibles nunca se exponene en código

## 🛠️ Desarrollo

### Estructura del Backend

El backend sigue una arquitectura **modular y escalable**:

```
app/
├── api/              # Routers y endpoints
├── core/             # Servicios principales
├── models/           # Modelos Pydantic
├── config.py         # Configuración centralizada
└── dependencies.py   # Inyección de dependencias (DI)
```

**Servicios principales:**

- **ProspectingService:** Integración con Google Maps Places API
- **EnrichmentService:** Análisis de datos con IA (Claude vía GitHub Models)
- **ImageAnalyzer:** Análisis visual de fotos del negocio
- **OutreachService:** Redacción y envío de emails con IA
- **WebScraperAdvanced:** Extracción de datos adicionales de websites

### Estructura del Frontend

El frontend usa **Next.js App Router** con estructura moderna:

```
src/
├── app/              # Next.js App Router
│   ├── page.tsx      # Home
│   ├── layout.tsx    # Layout global
│   ├── dashboard/    # Panel de control
│   ├── login/        # Autenticación
│   └── prospects/    # Detalle de prospectos
├── lib/              # Utilidades y clientes
│   ├── api-client.ts # Cliente HTTP (axios-like)
│   └── supabase/     # Cliente Supabase
└── types/            # Tipos TypeScript
```

**Componentes principales:**

- **ProspectingForm:** Búsqueda de nuevos negocios
- **ProspectsTable:** Tabla interactiva con prospectos
- **ProspectDetailView:** Vista detallada de un prospecto
- **DashboardClient:** Panel principal interactivo

## 🐛 Solución de Problemas

### El frontend no se conecta al backend

```
Error: Failed to fetch from /api/...
```

**Solución:**
- Verifica que el backend esté corriendo en `http://localhost:8000`
- Revisa que `NEXT_PUBLIC_API_URL` en `.env.local` apunte a la URL correcta
- Comprueba que CORS esté configurado correctamente en `backend/app/config.py`

### "Missing required environment variables"

```
RuntimeError: Missing required environment variables: GOOGLE_MAPS_API_KEY, ...
```

**Solución:**
- Revisa que todas las variables en `.env` (backend) estén presentes y sin espacios
- Verifica que las claves no contengan comillas extra
- Reinicia el backend después de cambiar `.env`

### Google Maps retorna 0 resultados

**Verificaciones:**
- ¿Habilitaste **Places API (New)** en Google Cloud Console?
- ¿Tu API Key tiene restricciones de API? (debe incluir Places API (New))
- ¿Escribiste correctamente la ciudad? (ej: "Madrid, España")
- ¿El tipo de negocio existe en esa zona?

### Los emails no se envían

**Verificaciones:**
- ¿Creaste una API Key en Resend?
- ¿Verificaste un dominio en Resend?
- ¿`FROM_EMAIL` coincide con un dominio verificado?
- ¿El token de GitHub Models es válido?

### Error de "unauthorized" en Supabase

**Solución:**
- Inicia sesión primero en el login page
- Verifica que el token JWT se guarde correctamente
- Limpia cookies y localStorage si cambias claves de Supabase

## 🚀 Deployment

### Deploying Frontend (Vercel)

```bash
# Conecta tu repositorio a Vercel
# Agrega variables de entorno en Vercel:
# - NEXT_PUBLIC_SUPABASE_URL
# - NEXT_PUBLIC_SUPABASE_ANON_KEY
# - NEXT_PUBLIC_API_URL (URL del backend)

# Vercel automáticamente deploy en cada push
```

### Deploying Backend (Railway/Render)

```bash
# Opción 1: Railway (recomendado)
# - Conecta tu repo en railway.app
# - Agrega variables de entorno
# - Deploy automático

# Opción 2: Render
# - Deploy via render.com
# - Especifica comando: uvicorn main:app --host 0.0.0.0 --port $PORT
```

### Base de datos (Supabase)

Supabase gestiona la base de datos automáticamente. Solo necesitas:
- Verificar que el schema de `supabase/schema.sql` esté ejecutado
- Configurar los permisos de Storage para el bucket `demos`

## 📚 Recursos Útiles

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Next.js Documentation](https://nextjs.org/docs)
- [Supabase Documentation](https://supabase.com/docs)
- [Google Maps Places API](https://developers.google.com/maps/documentation/places/web-service)
- [GitHub Models](https://github.blog/ai-and-ml/github-models/)
- [Resend Email API](https://resend.com/docs)

## 📈 Roadmap Futuro

- [ ] Soporte para múltiples idiomas
- [ ] Panel de análisis y métricas (conversion rates, etc.)
- [ ] Integración con CRM (Salesforce, HubSpot)
- [ ] Webhooks para automatizaciones externas
- [ ] Soporte para videos en las demos
- [ ] A/B testing de diferentes versiones de emails
- [ ] Sistema de templates para diferentes industrias
- [ ] Integración con SMS adicional (Twilio)
- [ ] Desktop app con Electron
- [ ] API pública para terceros

## 💡 Puntos Técnicos Destacables

### 🔄 Async/Await en Backend
El backend usa **programación asíncrona** con FastAPI para manejar múltiples solicitudes simultáneamente sin bloqueos.

### 🎯 Validación con Pydantic v2
Todos los datos se validan automáticamente contra esquemas Pydantic con mensajes de error claros.

### 🗄️ PostgreSQL con Row Level Security
Cada usuario tiene acceso aislado a sus datos directamente en la BD, sin lógica de aplicación.

### 🤖 Uso de LLMs sin costos
Integración con **GitHub Models** (gratis para usuarios de GitHub) usando Claude GPT-4o.

### 🖼️ Análisis de Imágenes
Procesamiento de fotos del negocio con Pillow para análisis visual automático.

### ⚡ Frontend Moderno
Next.js 14 con App Router, TypeScript, Tailwind CSS y SSR para mejor UX y SEO.

## 📝 Licencia

Este proyecto está bajo licencia **MIT**. Eres libre de usarlo, modificarlo y distribuirlo.

## 👤 Autor

**Mateo** — Desarrollador Full Stack

- GitHub: [@mateo-tu-usuario](https://github.com)
- LinkedIn: [Mateo](https://linkedin.com)
- Email: contacto@mateo.dev

## 🤝 Contribuciones

¡Las contribuciones son bienvenidas! Si encontraste un bug o tienes una idea:

1. **Fork** el repositorio
2. **Crea una rama** para tu feature (`git checkout -b feature/AmazingFeature`)
3. **Commit** tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. **Push** a la rama (`git push origin feature/AmazingFeature`)
5. **Abre un Pull Request**

## ⭐ Si te fue útil...

Si este proyecto te ayudó, considéra darle una ⭐ en GitHub. ¡Significa mucho!

---

<div align="center">

**Construido con ❤️ para automatizar tu pipeline de ventas**

[⬆ Volver arriba](#-prospector-web-ia)

</div>
