# Plan — Document Portal (version_luiram)

> Copia viva del plan de implementación. Plan maestro en Cursor: `document_portal_paso_a_paso_351237bf.plan.md`

## Checklist de fases

| Fase | Descripción | Estado |
|------|-------------|--------|
| 0a | PLAN.md, AGENTS.md, regla Cursor | [x] |
| 0b | Conda, requirements, pip install, .env | [x] pip OK; revisar API keys reales en `.env` |
| 1 | exception, logger, config_loader, config.yaml | [x] |
| 2 | model/models.py, prompt/prompt_library.py | [x] |
| 3 | utils/model_loader.py | [x] smoke test OK (gemini-embedding-001 + Groq LLM) |
| 4 | utils/document_ops.py, utils/file_io.py | [x] |
| 5 | src/document_ingestion/data_ingestion.py | [x] |
| 6 | DocumentAnalyzer (análisis PDF) | [x] |
| 7 | DocumentComparatorLLM (comparación) | [x] |
| 8 | ConversationalRAG (chat FAISS) | [x] |
| 9 | FastAPI + templates + static | [x] |
| 10 | Pytest + GitHub Actions CI | [x] |
| 11 | Dockerfile + prueba local | [x] archivos listos; verificar con `docker build` cuando Docker esté instalado |
| 12 | Despliegue AWS ECS (Modo B) | [x] |

**Leyenda:** `[ ]` pendiente · `[~]` en curso · `[x]` completada

---

## Registro de sesiones

| Fecha | Fase | Notas |
|-------|------|-------|
| 26 jun 2026 | 12 | Teardown AWS Modo B completado (ECS, ECR, CloudWatch, secret programado 7d) |
| 26 jun 2026 | 12 | Modo B AWS validado (ECS Fargate, ECR, Secrets); `IMPLEMENTACION-FASES.md` + skill Cursor |
| 25 jun 2026 | 11 | Dockerfile + .dockerignore en version_luiram |
| 25 jun 2026 | 10 | tests/test_unit_cases.py — 3 tests OK; workflow CI en `.github/workflows/ci.yaml` |
| 25 jun 2026 | 9 | api/main.py + UI — `/health` 200, homepage con tabs |
| 25 jun 2026 | 8 | retrieval.py — ConversationalRAG cargó FAISS y respondió vía cadena LCEL |
| 25 jun 2026 | 7 | document_comparator.py — comparación página a página (DataFrame Page/Changes) |
| 25 jun 2026 | 6 | data_analysis.py — DocumentAnalyzer extrajo metadata JSON vía Groq LLM |
| 25 jun 2026 | 5 | data_ingestion.py — ChatIngestor indexó sample.txt; `faiss_index/<session_id>/index.faiss` OK |
| 24 jun 2026 | 2 | model/models.py, prompt/prompt_library.py — verificación OK |
| 24 jun 2026 | 0a | Creados PLAN.md, AGENTS.md; regla en `version_luiram/.cursor/rules/` y copia en `.cursor/rules/` (raíz repo) |

---

## Ubicación y reglas

- **Trabajo:** `version_luiram/` (esta carpeta)
- **Referencia (solo lectura):** raíz del repo (`api/`, `src/`, `utils/`, etc.)
- **Regla Cursor (detectada por el IDE):** `.cursor/rules/document-portal-luiram.mdc` en la raíz del repo

---

## Fase 0 — Entorno

### 0a — Trazabilidad [x]

- [x] `PLAN.md`
- [x] `AGENTS.md`
- [x] `.cursor/rules/document-portal-luiram.mdc` (raíz del repo + copia en version_luiram)

### 0b — Dependencias [x]

- [x] Carpeta `version_luiram/`
- [x] `conda create -p .\env python=3.10`
- [x] `conda activate` con ruta absoluta
- [x] `requirements.txt`, `setup.py`, `.gitignore`, `versions.py`
- [x] `pip install -r requirements.txt` + `pip install -e .`
- [~] `.env` creado desde `.env.example` — **reemplaza las API keys de prueba por las tuyas**
- [x] Verificación `import langchain, fastapi, faiss` → OK

**Verificación:**
```powershell
python -c "import langchain, fastapi, faiss; print('OK')"
python versions.py
```

---

## Fase 1 — Infraestructura transversal

1. `exception/custom_exception.py` — ref: `../exception/custom_exception.py`
2. `logger/custom_logger.py` + `logger/__init__.py` — ref: `../logger/`
3. `utils/config_loader.py` — ref: `../utils/config_loader.py`
4. `config/config.yaml` — ref: `../config/config.yaml`

**Verificación:**
```python
from logger import GLOBAL_LOGGER as log
from utils.config_loader import load_config
log.info("test")
print(load_config()["llm"]["google"]["model_name"])
```

---

## Fase 2 — Contratos y prompts

1. `model/models.py` — ref: `../model/models.py`
2. `prompt/prompt_library.py` — ref: `../prompt/prompt_library.py`

---

## Fase 3 — ModelLoader

- `utils/model_loader.py` — ref: `../utils/model_loader.py`

**Verificación:** `python -m utils.model_loader`

---

## Fase 4 — Operaciones con documentos

- `utils/document_ops.py`, `utils/file_io.py` — ref: `../utils/`

---

## Fase 5 — Ingesta

- `src/document_ingestion/data_ingestion.py` — clases: DocHandler, DocumentComparator, FaissManager, ChatIngestor

**Verificación:** existe `faiss_index/<session_id>/index.faiss`

---

## Fase 6 — Análisis

- `src/document_analyzer/data_analysis.py` — `DocumentAnalyzer` (prompt + LLM + `JsonOutputParser` → `Metadata`)

**Verificación:** `analyze_document(text)` devuelve JSON con `Title`, `Summary`, `Author`, etc.

---

## Fase 7 — Comparación

- `src/document_compare/document_comparator.py` — `DocumentComparatorLLM` (prompt comparación → `SummaryResponse` → `pd.DataFrame`)

**Verificación:** `compare_documents(combined_text)` devuelve DataFrame con columnas `Page` y `Changes`.

---

## Fase 8 — Chat RAG

- `src/document_chat/retrieval.py` — `ConversationalRAG` (LCEL: contextualize → retrieve → QA)
- Guía teórica: `../notebook/experiments.ipynb`

**Verificación:** indexar con `ChatIngestor`, luego `load_retriever_from_faiss` + `invoke(question)` devuelve respuesta.

---

## Fase 9 — API + UI

Endpoints: `GET /`, `GET /health`, `POST /analyze`, `POST /compare`, `POST /chat/index`, `POST /chat/query`

- [`api/main.py`](api/main.py) — FastAPI con CORS, monta `/static`, Jinja2 templates
- [`templates/index.html`](templates/index.html) — UI con tabs Analysis / Compare / Chat
- [`static/style.css`](static/style.css) — tema oscuro

**Verificación:**
```powershell
cd version_luiram
uvicorn api.main:app --host 127.0.0.1 --port 8080 --reload
# http://127.0.0.1:8080/health → {"status":"ok"}
```

---

## Fase 10 — Tests

- [`tests/test_unit_cases.py`](tests/test_unit_cases.py) — `test_home`, `test_health`, `test_generate_session_id_format`
- [`.github/workflows/ci.yaml`](.github/workflows/ci.yaml) — GitHub Actions (Python 3.10, `pytest tests/ -v`)

**Verificación:**
```powershell
cd version_luiram
pytest tests/ -v
```

**Nota GitHub:** El workflow activo está en [`.github/workflows/version_luiram-ci.yaml`](../.github/workflows/version_luiram-ci.yaml) (raíz del repo). La copia en `version_luiram/.github/workflows/ci.yaml` es plantilla de referencia.

---

## Fase 11 — Docker

- [`Dockerfile`](Dockerfile) — Python 3.10-slim, `pip install`, uvicorn en `:8080`
- [`.dockerignore`](.dockerignore) — excluye `env/`, `.env`, `data/`, `faiss_index/`

**Verificación** (desde `version_luiram/`, con [Docker Desktop](https://www.docker.com/products/docker-desktop/) instalado):

```powershell
cd version_luiram
docker build -t document-portal-luiram .
docker run --rm -p 8080:8080 --env-file .env document-portal-luiram
# http://127.0.0.1:8080/health
```

Opcional — persistir índices FAISS y uploads:

```powershell
docker run --rm -p 8080:8080 --env-file .env `
  -v "${PWD}/data:/app/data" `
  -v "${PWD}/faiss_index:/app/faiss_index" `
  document-portal-luiram
```

---

## Fase 12 — AWS ECS (Modo B) [x]

- Despliegue manual: Secrets Manager → ECR → IAM → ECS Fargate → probar → teardown
- Retrospectiva: [`IMPLEMENTACION-FASES.md`](IMPLEMENTACION-FASES.md)
- Skill Cursor: [`.cursor/skills/document-portal-luiram/`](../.cursor/skills/document-portal-luiram/SKILL.md)
- Referencia: `../instruction_for_deployment.txt`, `../incline_policy.json`
- Workflow `aws.yaml`: desactivado (Modo B)

---

## Estructura objetivo

```
version_luiram/
├── PLAN.md
├── AGENTS.md
├── .cursor/rules/
├── api/main.py
├── config/config.yaml
├── exception/  logger/  model/  prompt/
├── src/  (document_analyzer, document_chat, document_compare, document_ingestion)
├── static/  templates/  tests/  utils/
├── .env  env/  requirements.txt  setup.py  Dockerfile
```

---

## Próximo paso

**Proyecto Fase 0–12 cerrado.** Teardown AWS Modo B completado (26 jun 2026). App disponible en local/Docker con `.env`. Referencia: `IMPLEMENTACION-FASES.md`, `TEARDOWN-AWS.md`.
