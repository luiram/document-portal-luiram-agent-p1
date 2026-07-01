# Document Portal

Portal de documentos con análisis PDF, comparación y chat RAG (FAISS + LangChain + FastAPI).

- [PLAN.md](./PLAN.md) — checklist de implementación
- [AGENTS.md](./AGENTS.md) — contexto para el agente Cursor
- [IMPLEMENTACION-FASES.md](./IMPLEMENTACION-FASES.md) — retrospectiva por fase
- [TEARDOWN-AWS.md](./TEARDOWN-AWS.md) — guía de apagado AWS Modo B

> Código de referencia del curso original: rama [`reference-original`](../../tree/reference-original).

## Inicio rápido

```powershell
conda activate .\env
pip install -r requirements.txt
pip install -e .
uvicorn api.main:app --host 127.0.0.1 --port 8080 --reload
```
