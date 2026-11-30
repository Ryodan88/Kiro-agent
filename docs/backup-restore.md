# Respaldo y restauración

ProcessHub guarda toda la información en un archivo de base de datos SQLite
(por defecto `backend/processhub.db`). Respaldar es tan simple como copiar ese
archivo; la aplicación lo automatiza.

## Dónde se guardan los respaldos

En la carpeta indicada por la variable de entorno `BACKUP_DIR` del backend
(por defecto `backend/backups/`). Cada respaldo es un archivo
`processhub-AAAAMMDD-HHMMSS.db`.

## Desde la interfaz (recomendado)

1. Abre la aplicación y entra a **Configuración** en el menú lateral.
2. **Crear respaldo:** genera una copia con la fecha y hora actuales.
3. **Restaurar:** elige un respaldo de la lista y confirma. Antes de
   reemplazar, se guarda automáticamente una copia de seguridad de los datos
   actuales (`pre-restore-...db`) por si necesitas revertir.
4. Tras restaurar, recarga la página del navegador para ver los datos.

## Desde la API

- Crear respaldo: `POST /api/backups`
- Listar respaldos: `GET /api/backups`
- Restaurar: `POST /api/backups/restore` con cuerpo `{"filename": "processhub-....db"}`

## Manualmente (copia de archivo)

Con el backend detenido, copia el archivo de base de datos a un lugar seguro:

- **Windows (PowerShell):** `Copy-Item backend\processhub.db backend\backups\copia.db`
- **macOS / Linux:** `cp backend/processhub.db backend/backups/copia.db`

Para restaurar, reemplaza `backend/processhub.db` por el archivo de respaldo
(con el backend detenido).

## Recomendaciones

- Haz un respaldo antes de aplicar migraciones o de cargar/limpiar datos.
- Guarda copias importantes fuera del equipo (por ejemplo, en un almacenamiento
  externo o en la nube).
- Los respaldos contienen todos los datos; trátalos con el mismo cuidado que la
  base de datos original.
