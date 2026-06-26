# Document Portal — version_luiram

## Objetivo

Reconstruir paso a paso el Document Portal (análisis de PDFs, comparación de documentos y chat RAG con FAISS) **sin copiar masivamente** el código de referencia de la raíz del repo. El aprendizaje es implementar, validar y solo entonces consultar la referencia si hay bloqueo.

## Carpetas

| Rol | Ruta |
|-----|------|
| **Implementación (escribir aquí)** | `version_luiram/` |
| **Referencia (solo lectura)** | `../api`, `../src`, `../utils`, `../config`, etc. |

## Stack

- Python 3.10 (Conda en `version_luiram/env/`)
- LangChain, FastAPI, Uvicorn, FAISS
- LLM/embeddings: Google Gemini + Groq (API keys en `.env`)

## Progreso actual

- **Fase activa:** 12 (despliegue AWS ECS)
- **Última sesión:** 25 jun 2026
- **Completado:** Fase 11 — `Dockerfile` + `.dockerignore` (verificación local requiere Docker Desktop)
- **Config actual:** embeddings `models/gemini-embedding-001`, LLM Groq `llama-3.3-70b-versatile`, `LLM_PROVIDER=groq`
- **Siguiente:** Fase 12 — AWS ECS + credenciales GitHub
- **Detalle por fase:** ver checklist en [PLAN.md](./PLAN.md)

## Convenciones

1. No modificar archivos fuera de `version_luiram/` (salvo actualizar este plan de referencia en `.cursor/plans/` si aplica).
2. Validar cada fase con el comando de verificación antes de continuar.
3. `.env` y `env/` nunca se commitean.
4. Al completar una fase, actualizar el checklist en `PLAN.md` y esta sección "Progreso actual".

## Cómo retomar en Cursor

Di: *"Continúa el plan en version_luiram según PLAN.md y AGENTS.md"*
