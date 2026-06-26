---
name: document-portal-luiram
description: >-
  Guides step-by-step implementation of Document Portal in version_luiram/
  (phases 0-12) and AWS Modo B deployment (ECS Fargate, ECR, Secrets Manager,
  IAM). Use when continuing PLAN.md, deploying document-portal-luiram to AWS,
  troubleshooting ECS/ECR/secrets, or retaking the version_luiram build.
---

# Document Portal — version_luiram

## Scope

- **Write code only in** `version_luiram/`
- **Reference (read-only):** repo root (`api/`, `src/`, `utils/`, etc.)
- **Never commit:** `.env`, `env/`, API keys

## Stack defaults

| Component | Value |
|-----------|--------|
| Python | 3.10 (Conda `version_luiram/env/`) |
| Embeddings | `models/gemini-embedding-001` (Google) |
| LLM | Groq `llama-3.3-70b-versatile` |
| `LLM_PROVIDER` | `groq` (required in local `.env` **and** ECS task env) |
| Port | 8080 |

## Phase workflow (0–12)

Validate each phase before continuing. Full history: [reference.md](reference.md) and `version_luiram/IMPLEMENTACION-FASES.md`.

```
- [ ] 0a  PLAN.md, AGENTS.md, Cursor rule
- [ ] 0b  Conda, pip install, .env
- [ ] 1   exception, logger, config_loader, config.yaml
- [ ] 2   model/models.py, prompt/prompt_library.py
- [ ] 3   utils/model_loader.py → python -m utils.model_loader
- [ ] 4   utils/document_ops.py, utils/file_io.py
- [ ] 5   data_ingestion.py → faiss_index/<session>/index.faiss
- [ ] 6   DocumentAnalyzer → JSON Metadata
- [ ] 7   DocumentComparatorLLM → DataFrame Page/Changes
- [ ] 8   ConversationalRAG → index + invoke
- [ ] 9   api/main.py + templates + static → /health 200
- [ ] 10  pytest + version_luiram-ci.yaml
- [ ] 11  Dockerfile + docker run --env-file .env
- [ ] 12  AWS Modo B (manual) — see below
```

## Local verification commands

```powershell
cd version_luiram
python -c "import langchain, fastapi, faiss; print('OK')"
python -m utils.model_loader
pytest tests/ -v
uvicorn api.main:app --host 127.0.0.1 --port 8080 --reload
docker build -t document-portal-luiram .
docker run --rm -p 8080:8080 --env-file .env document-portal-luiram
```

## AWS Modo B — deployment checklist

**Modo B** = manual deploy once, validate, teardown. **Do not** re-enable `.github/workflows/aws.yaml` without user consent.

### Order

| Step | Service | Action |
|------|---------|--------|
| 1 | Secrets Manager | Secret `document-portal/api_keys` — **Other type**, JSON plaintext |
| 2 | ECR | Repo `document-portal-luiram`, `docker push` |
| 3 | IAM user | e.g. `*-cli` + `AmazonEC2ContainerRegistryPowerUser` for CLI push |
| 4 | IAM role | `ecsTaskExecutionRole` (Task **Execution** Role) + inline `AllowSecretsAccess` |
| 5 | ECS | Cluster → task definition → service (Fargate, public IP) |
| 6 | Test | `http://PUBLIC_IP:8080/health` (no angle brackets in URL) |
| 7 | Teardown | Stop service, delete cluster, ECR, secret, logs, SG |

### Secrets Manager JSON (example shape)

```json
{
  "GOOGLE_API_KEY": "...",
  "GROQ_API_KEY": "...",
  "LLM_PROVIDER": "groq",
  "ENV": "production"
}
```

- Secrets live in **AWS**, not GitHub
- Cost: ~$0.40/month per secret while it exists — delete on teardown

### ECR push

```powershell
aws ecr get-login-password --region us-east-2 | docker login --username AWS --password-stdin ACCOUNT_ID.dkr.ecr.us-east-2.amazonaws.com
docker tag document-portal-luiram:latest ACCOUNT_ID.dkr.ecr.us-east-2.amazonaws.com/document-portal-luiram:latest
docker push ACCOUNT_ID.dkr.ecr.us-east-2.amazonaws.com/document-portal-luiram:latest
```

Requires **AWS CLI** (`winget install Amazon.AWSCLI`) and IAM **Access Key** (`AKIA...`), not console password.

### IAM role `ecsTaskExecutionRole`

1. Create role: **Task Execution Role for Elastic Container Service**
2. Attach: `AmazonECSTaskExecutionRolePolicy`
3. Inline policy `AllowSecretsAccess`:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": "secretsmanager:GetSecretValue",
    "Resource": "arn:aws:secretsmanager:us-east-2:ACCOUNT_ID:secret:document-portal/api_keys-*"
  }]
}
```

### ECS task definition (minimum)

| Field | Value |
|-------|--------|
| Launch | Fargate |
| CPU / Memory | 1 vCPU / 4 GB (2 GB min; FAISS may need more) |
| Execution role | `ecsTaskExecutionRole` |
| Image | `ACCOUNT_ID.dkr.ecr.us-east-2.amazonaws.com/document-portal-luiram:latest` |
| Port | 8080 TCP |
| Env `ENV` | `production` |
| Env `LLM_PROVIDER` | `groq` (**required** — secret JSON alone is insufficient) |
| Secret `API_KEYS` | ValueFrom = full ARN of secret |
| Logs | `awslogs` → `/ecs/document-portal-td`, region `us-east-2` |

Container memory limit must not exceed task memory.

### ECS service networking

- VPC default, all public subnets
- **Public IP: Enabled**
- Security group: TCP **8080** from **your IP/32** (not `0.0.0.0/0`)
- No load balancer

### Service-linked role

If cluster create fails with `Unable to assume the service linked role`:

```bash
aws iam create-service-linked-role --aws-service-name ecs.amazonaws.com
```

`has been taken` = role already exists — retry cluster create; check CloudFormation for failed stacks.

## Production keys (`model_loader.py`)

- Local/Docker: `GOOGLE_API_KEY`, `GROQ_API_KEY`, `LLM_PROVIDER` in `.env`
- ECS: `API_KEYS` JSON from Secrets Manager + **`LLM_PROVIDER` as plain env var**
- Default LLM provider if unset: **google** → quota errors on `gemini-2.0-flash`

## Teardown order

Full console guide: `version_luiram/TEARDOWN-AWS.md` (use **root** console; `luiram-cli` lacks ECS permissions).

1. ECS service desired count → 0, delete service, delete cluster
2. ECR repo/images
3. Secrets Manager secret
4. CloudWatch log group `/ecs/document-portal-td`
5. Security group `ecs-document-portal-sg`

## Troubleshooting

See [troubleshooting.md](troubleshooting.md) for error → solution mapping.

## Additional resources

- Full phase retrospective: `version_luiram/IMPLEMENTACION-FASES.md`
- Live checklist: `version_luiram/PLAN.md`
- Agent context: `version_luiram/AGENTS.md`
