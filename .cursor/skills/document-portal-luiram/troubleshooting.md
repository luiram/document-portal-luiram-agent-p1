# Troubleshooting — Document Portal AWS Modo B

## Fase 12 — errores frecuentes

| # | Síntoma / error | Causa | Solución |
|---|-----------------|-------|----------|
| 1 | ¿Dónde van las API keys? | Confusión GitHub vs AWS | **Secrets Manager** (AWS). GitHub Secrets solo para CI/CD ECS (desactivado en Modo B) |
| 2 | Cargo ~$0.40/mes | Secret activo en Secrets Manager | Borrar secret en teardown |
| 3 | Secret tipo RDS | Tipo incorrecto al crear | **Otro tipo de secreto** + JSON plaintext |
| 4 | `aws` no reconocido | AWS CLI no instalado | `winget install Amazon.AWSCLI`, reiniciar terminal |
| 5 | `InvalidClientTokenId` | Usuario/contraseña en `aws configure` | Crear IAM user → Access Key `AKIA...` + secret largo |
| 6 | 0 usuarios IAM | Cuenta raíz vs IAM | Crear usuario CLI (ej. `*-cli`) con política ECR |
| 7 | `Unable to assume service linked role` | Falta `AWSServiceRoleForECS` | CloudShell: `aws iam create-service-linked-role --aws-service-name ecs.amazonaws.com` |
| 8 | `has been taken` al crear SLR | Rol ya existe | Reintentar crear cluster; limpiar stack CFN fallido |
| 9 | `AllowSecretsAccess` no en lista | Es política custom | IAM rol → **Crear política inline** (no adjuntar administrada) |
| 10 | Rol ECS incorrecto | Task Role vs Execution Role | Usar **Task Execution Role for ECS** |
| 11 | Timeout en navegador | SG `default` sin 8080 | Crear SG con TCP 8080 desde tu IP/32 |
| 12 | Sin opción "Mi IP" en ECS | UI limitada | Origen **Personalizado** + `X.X.X.X/32` |
| 13 | Yahoo en lugar de `/health` | URL con `<IP>` | `http://18.x.x.x:8080/health` sin `<` `>` |
| 14 | `RESOURCE_EXHAUSTED` Gemini | `LLM_PROVIDER` no en ECS env | Añadir env `LLM_PROVIDER=groq` en task definition |
| 15 | Secret JSON tiene `LLM_PROVIDER` pero falla | Código lee `os.getenv`, no JSON | Variable de entorno explícita en task def |
| 16 | Task no arranca por memoria | Límite contenedor > tarea | Alinear memoria o subir task a 4 GB |
| 17 | `CannotPullContainerError` | ECR o execution role | Verificar URI imagen y `AmazonECSTaskExecutionRolePolicy` |
| 18 | `ResourceInitializationError` secret | Sin permiso GetSecretValue | Política inline `AllowSecretsAccess` en rol |
| 19 | CI `aws.yaml` rojo | Sin credenciales GitHub AWS | Esperado; workflow desactivado en Modo B |
| 20 | Embeddings fallan, LLM OK | Cuota Google | Revisar Google AI Studio / billing |

## Diagnóstico rápido ECS

1. Task **STOPPED** → leer **Motivo de detención**
2. CloudWatch → `/ecs/document-portal-td` → logs del contenedor
3. `/health` OK pero features fallan → APIs externas (Groq/Google), no AWS
4. `/health` timeout → security group o IP pública

## Diagnóstico local

| Síntoma | Acción |
|---------|--------|
| Puerto 8080 en uso | Matar uvicorn previo |
| `import` falla | `conda activate` + `pip install -e .` |
| Docker sin keys | `docker run --env-file .env` |
