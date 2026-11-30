// Gestion del fondo de pantalla personalizable.
// El fondo elegido por el usuario se guarda en el navegador (localStorage) como
// una imagen en base64, de modo que persiste entre sesiones en ese equipo.

const STORAGE_KEY = "processhub:background";
const DEFAULT_BG = 'url("/background-default.jpg")';

/** Aplica al documento el fondo guardado (o el de por defecto). */
export function applySavedBackground(): void {
  const saved = localStorage.getItem(STORAGE_KEY);
  const value = saved ? `url("${saved}")` : DEFAULT_BG;
  document.documentElement.style.setProperty("--app-background", value);
}

/** Indica si hay un fondo personalizado guardado. */
export function hasCustomBackground(): boolean {
  return localStorage.getItem(STORAGE_KEY) !== null;
}

/** Guarda y aplica una imagen subida por el usuario. */
export function setCustomBackground(dataUrl: string): void {
  localStorage.setItem(STORAGE_KEY, dataUrl);
  document.documentElement.style.setProperty("--app-background", `url("${dataUrl}")`);
}

/** Vuelve al fondo por defecto. */
export function resetBackground(): void {
  localStorage.removeItem(STORAGE_KEY);
  document.documentElement.style.setProperty("--app-background", DEFAULT_BG);
}

/** Lee un archivo de imagen como data URL (base64). */
export function readImageAsDataUrl(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result as string);
    reader.onerror = () => reject(new Error("No se pudo leer la imagen."));
    reader.readAsDataURL(file);
  });
}
