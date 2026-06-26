# Document Portal `version_luiram` — Registro de implementación por fases

> **Proyecto:** Document Portal (análisis PDF, comparación, chat RAG con FAISS)  
> **Repo:** `luiram/document-portal-luiram-agent-p1`  
> **Carpeta de trabajo:** `version_luiram/`  
> **Región AWS (Modo B):** `us-east-2` (Ohio)  
> **Fecha cierre Fase 12 Modo B:** 26 jun 2026

---

## Resumen ejecutivo

| Área | Resultado |
|------|-----------|
| App local (Conda + FastAPI) | ✅ 3 pestañas operativas |
| Docker local | ✅ `docker build` + `docker run` |
| CI GitHub Actions | ✅ `.github/workflows/version_luiram-ci.yaml` |
| AWS Modo B (manual) | ✅ ECS Fargate + ECR + Secrets Manager |
| Workflow ECS automático | ❌ Desactivado a propósito (Modo B) |

**Stack final:** Python 3.10 · LangChain · FastAPI · FAISS · embeddings Google `gemini-embedding-001` · LLM Groq `llama-3.3-70b-versatile` (`LLM_PROVIDER=groq`).

**Skill Cursor asociado:** `.cursor/skills/document-portal-luiram/SKILL.md`

---

## Fase 0 — Entorno y trazabilidad

### Qué se desarrolló

| Subfase | Entregables |
|---------|-------------|
| **0a** | `PLAN.md`, `AGENTS.md`, regla Cursor `.cursor/rules/document-portal-luiram.mdc` |
| **0b** | Conda Python 3.10 en `env/`, `requirements.txt`, `setup.py`, `.env` desde `.env.example`, `pip install -e .` |

### Verificación

```powershell
python -c "import langchain, fastapi, faiss; print('OK')"
```

### Dificultades y soluciones

| Dificultad | Solución |
|------------|----------|
| Confusión entre carpeta de trabajo y referencia en la raíz | Regla clara: **escribir solo en `version_luiram/`**, referencia en solo lectura |
| `.env` con keys de ejemplo | Copiar `.env.example` y poner keys reales de Google y Groq; **nunca commitear** |

---

## Fase 1 — Infraestructura transversal

### Qué se desarrolló

- `exception/custom_exception.py` — excepciones de dominio
- `logger/custom_logger.py` — logging estructurado (`GLOBAL_LOGGER`)
- `utils/config_loader.py` — carga de `config/config.yaml`
- `config/config.yaml` — modelos LLM, embeddings, parámetros RAG

### Dificultades y soluciones

| Dificultad | Solución |
|------------|----------|
| Duplicar lógica de la referencia sin entenderla | Implementar primero; consultar `../` solo ante bloqueo |

---

## Fase 2 — Contratos y prompts

### Qué se desarrolló

- `model/models.py` — Pydantic: `Metadata`, `SummaryResponse`, etc.
- `prompt/prompt_library.py` — prompts para análisis, comparación y RAG

---

## Fase 3 — ModelLoader

### Qué se desarrolló

- `utils/model_loader.py`:
  - `ApiKeyManager` — keys desde `.env` (local) o JSON `API_KEYS` (ECS)
  - `ModelLoader` — embeddings Google + LLM según `LLM_PROVIDER`

### Verificación

```powershell
python -m utils.model_loader
```

### Dificultades y soluciones

| Dificultad | Solución |
|------------|----------|
| Elegir modelo de embedding | `models/gemini-embedding-001` en `config.yaml` |
| LLM por defecto es Google si no hay `LLM_PROVIDER` | En local: `LLM_PROVIDER=groq` en `.env`; en ECS: variable de entorno explícita (ver Fase 12) |

---

## Fase 4 — Operaciones con documentos

### Qué se desarrolló

- `utils/document_ops.py` — extracción de texto PDF
- `utils/file_io.py` — lectura/escritura de archivos

---

## Fase 5 — Ingesta (FAISS)

### Qué se desarrolló

- `src/document_ingestion/data_ingestion.py`:
  - `DocHandler`, `DocumentComparator`, `FaissManager`, `ChatIngestor`
  - Persistencia en `faiss_index/<session_id>/`

### Verificación

Existencia de `faiss_index/<session_id>/index.faiss` tras indexar.

### Dificultades y soluciones

| Dificultad | Solución |
|------------|----------|
| Índices por sesión vs global | `use_session_faiss` en UI; rutas bajo `faiss_index/<session_id>/` |

---

## Fase 6 — Análisis de documentos

### Qué se desarrolló

- `src/document_analyzer/data_analysis.py` — `DocumentAnalyzer`
- Flujo: texto PDF → prompt → LLM → `JsonOutputParser` → `Metadata`

### Verificación

JSON con `Title`, `Summary`, `Author`, `PageCount`, etc.

---

## Fase 7 — Comparación de documentos

### Qué se desarrolló

- `src/document_compare/document_comparator.py` — `DocumentComparatorLLM`
- Salida: `pd.DataFrame` con columnas `Page` y `Changes`

---

## Fase 8 — Chat RAG

### Qué se desarrolló

- `src/document_chat/retrieval.py` — `ConversationalRAG`
- Cadena LCEL: contextualizar → recuperar (FAISS) → responder

### Dificultades y soluciones

| Dificultad | Solución |
|------------|----------|
| Embeddings siempre usan Google API | Normal; monitorizar cuota en Google AI Studio |
| FAISS en filesystem | Un solo worker en Docker/ECS (evitar races multi-proceso) |

---

## Fase 9 — API FastAPI + UI

### Qué se desarrolló

- `api/main.py` — endpoints: `/`, `/health`, `/analyze`, `/compare`, `/chat/index`, `/chat/query`
- `templates/index.html` — tabs Analysis / Compare / Chat
- `static/style.css` — tema oscuro

### Verificación

```powershell
uvicorn api.main:app --host 127.0.0.1 --port 8080 --reload
# http://127.0.0.1:8080/health → {"status":"ok"}
```

### Dificultades y soluciones

| Dificultad | Solución |
|------------|----------|
| Puerto 8080 ocupado | Matar proceso uvicorn previo o usar otro puerto |
| Placeholder en URL (`<IP>`) | Usar IP real **sin** `<` `>`: `http://18.117.219.46:8080/health` |

---

## Fase 10 — Tests y CI

### Qué se desarrolló

- `tests/test_unit_cases.py` — `test_home`, `test_health`, `test_generate_session_id_format`
- `.github/workflows/version_luiram-ci.yaml` (raíz del repo)

### Verificación

```powershell
pytest tests/ -v
```

### Dificultades y soluciones

| Dificultad | Solución |
|------------|----------|
| Primer push CI falló | Corregir workflow/rutas; pushes posteriores OK |
| Workflow en raíz vs `version_luiram/` | CI activo en **raíz**: `version_luiram-ci.yaml` |
| Workflow ECS (`aws.yaml`) rojo por credenciales AWS | Esperado; **desactivado** en Modo B |

---

## Fase 11 — Docker

### Qué se desarrolló

- `Dockerfile` — Python 3.10-slim, poppler, uvicorn `:8080`, **1 worker**
- `.dockerignore` — excluye `env/`, `.env`, `data/`, `faiss_index/`

### Verificación

```powershell
docker build -t document-portal-luiram .
docker run --rm -p 8080:8080 --env-file .env document-portal-luiram
```

### Dificultades y soluciones

| Dificultad | Solución |
|------------|----------|
| `git add` desde dentro de `version_luiram/` | Usar rutas desde raíz del repo |
| ¿Hace falta Conda para Docker? | **No**; Docker usa su propia imagen Python |
| Persistir FAISS entre reinicios | Volúmenes `-v` para `data/` y `faiss_index/` (opcional) |

---

## Fase 12 — AWS Modo B (despliegue manual)

### Objetivo Modo B

Desplegar **una vez** en AWS, validar en producción y **apagar todo** para evitar costos recurrentes. **Sin** GitHub Actions para ECS.

### Qué se configuró

| Componente | Detalle |
|------------|---------|
| **Secrets Manager** | Secret `document-portal/api_keys` (JSON con keys + metadata) |
| **ECR** | Repo `document-portal-luiram`, imagen `:latest` |
| **IAM usuario CLI** | `luiram-cli` + `AmazonEC2ContainerRegistryPowerUser` |
| **IAM rol ECS** | `ecsTaskExecutionRole` + política inline `AllowSecretsAccess` |
| **ECS** | Cluster `document-portal-cluster`, TD `document-portal-td:2`, servicio Fargate |
| **Red** | `awsvpc`, IP pública, SG `ecs-document-portal-sg` TCP 8080 desde IP/32 |
| **Budget** | `alerta-gasto-cero` (~1 USD) |

### Arquitectura

```
Usuario → http://IP:8080 → ECS Fargate Task
                              ├─ imagen ECR
                              ├─ API_KEYS (Secrets Manager)
                              ├─ ENV=production, LLM_PROVIDER=groq
                              └─ CloudWatch /ecs/document-portal-td
```

### Task definition — variables críticas

| Variable | Origen | Valor |
|----------|--------|--------|
| `ENV` | Env plain | `production` |
| `LLM_PROVIDER` | Env plain | `groq` |
| `API_KEYS` | ValueFrom (Secrets Manager) | ARN de `document-portal/api_keys` |

> **Importante:** `LLM_PROVIDER` en el JSON del secret **no basta**; `model_loader.py` lee `os.getenv("LLM_PROVIDER", "google")`.

### Verificación final

- `/health` → `{"status":"ok","service":"document-portal"}`
- Analysis, Compare, Chat operativos con revisión `document-portal-td:2`

### Dificultades y soluciones (Fase 12)

Ver tabla completa en [`.cursor/skills/document-portal-luiram/troubleshooting.md`](../.cursor/skills/document-portal-luiram/troubleshooting.md).

---

## Teardown (Modo B)

Guía paso a paso en consola: **`version_luiram/TEARDOWN-AWS.md`**

Orden recomendado para apagar costos:

1. ECS: desired count **0** → eliminar servicio → eliminar cluster
2. ECR: borrar imágenes/repo
3. Secrets Manager: eliminar `document-portal/api_keys`
4. CloudWatch: log group `/ecs/document-portal-td`
5. Security group `ecs-document-portal-sg`
6. (Opcional) rol `ecsTaskExecutionRole`, stack CloudFormation del cluster

---

## Comandos de referencia

```powershell
# Local
cd version_luiram
uvicorn api.main:app --host 127.0.0.1 --port 8080 --reload
pytest tests/ -v

# Docker
docker build -t document-portal-luiram .
docker run --rm -p 8080:8080 --env-file .env document-portal-luiram

# ECR push (sustituir ACCOUNT_ID)
aws ecr get-login-password --region us-east-2 | docker login --username AWS --password-stdin ACCOUNT_ID.dkr.ecr.us-east-2.amazonaws.com
docker tag document-portal-luiram:latest ACCOUNT_ID.dkr.ecr.us-east-2.amazonaws.com/document-portal-luiram:latest
docker push ACCOUNT_ID.dkr.ecr.us-east-2.amazonaws.com/document-portal-luiram:latest
```

---

## Archivos clave

| Archivo | Rol |
|---------|-----|
| `PLAN.md` | Checklist vivo por fase |
| `AGENTS.md` | Contexto para el agente Cursor |
| `IMPLEMENTACION-FASES.md` | Este documento |
| `config/config.yaml` | Modelos y parámetros |
| `utils/model_loader.py` | Keys y carga de modelos |
| `api/main.py` | API y UI |
| `Dockerfile` | Contenedor producción |
