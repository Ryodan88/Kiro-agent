# ProcessHub — Frontend

Interfaz de ProcessHub (React + TypeScript + Vite + Tailwind + React Router).

> Estado: **versión funcional completa con rediseño visual**. Interfaz estilo
> SaaS con fondo de paisaje, tarjetas de vidrio esmerilado (glassmorphism)
> sutil, acentos verdes, tipografía estilo Mac y logo de neurona. El fondo de
> pantalla se puede personalizar desde **Configuración → Apariencia** (la imagen
> se guarda en el navegador). Módulos: dashboard, procesos, actividades,
> flujograma, análisis, base de conocimiento, indicadores, historial y
> configuración (respaldo/restauración).

## Apariencia

- Fondo por defecto: `public/background-default.jpg`. Para cambiarlo de forma
  permanente, reemplaza ese archivo.
- Para cambiarlo desde la app: **Configuración → Apariencia → Subir fondo**.
- El lienzo del editor de flujogramas se mantiene sólido (fondo blanco) para
  máxima legibilidad del diagrama.

## Requisitos

- Node.js 20 o superior
- El **backend** en ejecución (ver `../backend/README.md`)

## Instalación

```bash
cd frontend
npm install
cp .env.example .env   # opcional en desarrollo
```

## Ejecutar en desarrollo

```bash
npm run dev
```

Abre http://localhost:5173. Las llamadas a `/api` se redirigen automáticamente
al backend en el puerto 8000 (configurado en `vite.config.ts`), así que **el
backend debe estar corriendo**.

## Build de producción

```bash
npm run build      # genera la carpeta dist/
npm run preview    # sirve el build localmente
```

## Estructura

```
frontend/src/
├─ components/
│  ├─ common/   # Toast, StatusBadge, componentes de UI
│  └─ layout/   # Sidebar, Shell, encabezado de página
├─ features/
│  ├─ dashboard/   # tablero principal
│  ├─ processes/   # listado y detalle de procesos
│  ├─ intake/      # formulario de levantamiento
│  └─ common/      # páginas temporales
├─ lib/        # cliente API, etiquetas, utilidades
└─ types/      # tipos TypeScript (reflejo de la API)
```
