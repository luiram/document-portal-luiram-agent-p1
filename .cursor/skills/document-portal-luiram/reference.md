# Reference — Document Portal version_luiram

## Canonical documentation

The full phase-by-phase retrospective (what was built, difficulties, solutions) lives in:

**`version_luiram/IMPLEMENTACION-FASES.md`**

Read that file for detailed narrative per phase (0–12).

## Project layout

```
version_luiram/
├── api/main.py              # FastAPI + endpoints
├── config/config.yaml       # LLM, embeddings, RAG params
├── utils/model_loader.py    # ApiKeyManager + ModelLoader
├── src/
│   ├── document_analyzer/
│   ├── document_compare/
│   ├── document_chat/
│   └── document_ingestion/
├── templates/  static/
├── tests/test_unit_cases.py
├── Dockerfile  .dockerignore
├── PLAN.md  AGENTS.md  IMPLEMENTACION-FASES.md
└── .env  env/             # gitignored
```

## Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/health` | Health check |
| GET | `/` | UI |
| POST | `/analyze` | PDF analysis |
| POST | `/compare` | PDF comparison |
| POST | `/chat/index` | FAISS index build |
| POST | `/chat/query` | RAG query |

## AWS Modo B resource names (reference)

Replace `ACCOUNT_ID` with your AWS account.

| Resource | Name |
|----------|------|
| Secret | `document-portal/api_keys` |
| ECR repo | `document-portal-luiram` |
| IAM CLI user | `luiram-cli` (example) |
| IAM execution role | `ecsTaskExecutionRole` |
| Cluster | `document-portal-cluster` |
| Task family | `document-portal-td` |
| Security group | `ecs-document-portal-sg` |
| Log group | `/ecs/document-portal-td` |
| Region | `us-east-2` |

## Related repo files (root)

| File | Notes |
|------|-------|
| `.github/workflows/version_luiram-ci.yaml` | Active CI for tests |
| `.github/workflows/aws.yaml` | ECS deploy — keep disabled for Modo B |
| `.github/workflows/task_definition.json` | Reference only (other account/region) |
| `incline_policy.json` | IAM policy templates — adapt ARNs |

## Retaking work in Cursor

User prompt: *"Continúa el plan en version_luiram según PLAN.md y AGENTS.md"*

Agent should load this skill when AWS deploy or phase continuation is involved.
