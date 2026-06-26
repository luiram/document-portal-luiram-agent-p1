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

- **Fases 0–12:** completadas (incl. AWS Modo B validado 26 jun 2026)
- **Config actual:** embeddings `models/gemini-embedding-001`, LLM Groq `llama-3.3-70b-versatile`, `LLM_PROVIDER=groq`
- **Documentación:** [IMPLEMENTACION-FASES.md](./IMPLEMENTACION-FASES.md) — retrospectiva por fase
- **Skill Cursor:** [`.cursor/skills/document-portal-luiram/`](../.cursor/skills/document-portal-luiram/SKILL.md) — guía operativa y AWS Modo B
- **Checklist:** [PLAN.md](./PLAN.md)
- **AWS Modo B:** desplegado, validado y **teardown completado** (26 jun 2026)
- **App en la nube:** apagada; usar local (`uvicorn`) o Docker con `.env`

## Convenciones

1. No modificar archivos fuera de `version_luiram/` (salvo skill en `.cursor/skills/`, reglas y CI en raíz).
2. Validar cada fase con el comando de verificación antes de continuar.
3. `.env` y `env/` nunca se commitean.
4. Al completar una fase, actualizar el checklist en `PLAN.md` y esta sección.

## Cómo retomar en Cursor

Di: *"Continúa el plan en version_luiram según PLAN.md y AGENTS.md"*

Para AWS o troubleshooting de despliegue, usar el skill **document-portal-luiram**.
