// Cliente HTTP centralizado para hablar con la API del backend.
import axios from "axios";

export const api = axios.create({
  // En desarrollo usa el proxy de Vite (/api -> backend). En produccion se
  // puede definir VITE_API_BASE_URL.
  baseURL: import.meta.env.VITE_API_BASE_URL || "",
  headers: { "Content-Type": "application/json" },
});

/** Extrae un mensaje de error legible desde una respuesta de la API. */
export function errorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail) && detail[0]?.msg) return detail[0].msg;
    return error.message;
  }
  return "Ocurrio un error inesperado.";
}
