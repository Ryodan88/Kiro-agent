# ProcessHub — Frontend

Interfaz de ProcessHub (React + TypeScript + Vite + Tailwind + React Router).

> Estado: **Fase 5 — conocimiento, indicadores e historial**. Se suman la
> **Base de conocimiento** (crear/editar, publicar y exportar en JSON/CSV/Excel/
> Markdown), los **Indicadores** (reporte con filtros y exportación a Excel/PDF)
> y la pestaña de **Historial** de versiones de cada proceso. Previamente ya
> estaban la interfaz principal, actividades, flujograma y análisis.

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
