# Teardown AWS — Modo B (document-portal-luiram)

> Apaga todos los recursos creados en Fase 12 para evitar costos recurrentes.  
> **Región:** `us-east-2` (Ohio)  
> **Cuenta:** usar la consola como **usuario raíz** o un IAM con permisos ECS/ECR/Secrets (no `luiram-cli`, que solo tiene ECR).

---

## Orden recomendado

| # | Recurso | ¿Cobra si queda activo? |
|---|---------|-------------------------|
| 1 | ECS servicio (desired count 0) | Fargate: sí, mientras haya tareas |
| 2 | ECS cluster | No directo; limpieza |
| 3 | ECR imágenes/repo | Almacenamiento (~centavos) |
| 4 | Secrets Manager | ~$0.40/mes por secret |
| 5 | CloudWatch Logs | Ingesta/almacenamiento |
| 6 | Security group | No |
| 7 | CloudFormation stack (opcional) | No |
| 8 | IAM rol/usuario (opcional) | No |

---

## Paso 1 — Parar y eliminar el servicio ECS

1. Consola → **ECS** → región **us-east-2**
2. **Clústeres** → `document-portal-cluster`
3. Pestaña **Servicios** → clic en `document-portal-td-service-pir4vo0a` (o nombre similar)
4. **Actualizar** → **Tareas deseadas: 0** → Actualizar
5. Esperar hasta **0 tareas en ejecución** (pestaña Tareas)
6. Volver al cluster → seleccionar el servicio → **Eliminar** → confirmar

---

## Paso 2 — Eliminar el cluster

1. **Clústeres** → `document-portal-cluster`
2. **Eliminar clúster** → confirmar (solo si no quedan servicios)

---

## Paso 3 — ECR

1. **ECR** → **Repositorios** → `document-portal-luiram`
2. Seleccionar imagen `latest` → **Eliminar**
3. **Eliminar repositorio** → confirmar

---

## Paso 4 — Secrets Manager

1. **Secrets Manager** → `document-portal/api_keys`
2. **Acciones** → **Eliminar secreto**
3. Elegir eliminación inmediata o período de recuperación (7–30 días)
   - Para cortar costo ya: **forzar eliminación sin período de recuperación** si la consola lo ofrece

---

## Paso 5 — CloudWatch Logs

1. **CloudWatch** → **Grupos de registros**
2. Buscar `/ecs/document-portal-td`
3. **Acciones** → **Eliminar grupo de registros**

---

## Paso 6 — Security group

1. **EC2** → **Grupos de seguridad**
2. Buscar `ecs-document-portal-sg` (o el creado en ECS)
3. **Eliminar** (solo si no está en uso; tras borrar ECS debería poder eliminarse)

---

## Paso 7 — CloudFormation (opcional)

1. **CloudFormation** → región **us-east-2**
2. Si existe stack `Infra-ECS-Cluster-document-portal-cluster-*` en estado completado:
   - **Eliminar pila** (si el cluster ya fue borrado manualmente, puede fallar; ignorar o vaciar recursos primero)

---

## Paso 8 — IAM (opcional, solo limpieza total)

| Recurso | ¿Borrar? |
|---------|----------|
| `ecsTaskExecutionRole` | Opcional si no reutilizas ECS |
| `luiram-cli` + access keys | Opcional; útil si volverás a hacer push ECR |
| `AWSServiceRoleForECS` | **No borrar** (rol de servicio AWS) |

---

## Verificación final

**Estado:** teardown completado 26 jun 2026 (ECS, cluster, ECR, CloudWatch; secret en eliminación programada; SG custom eliminado con ECS; `default` SG permanece — normal).

En consola, comprobar que no queden:

- [ ] Servicios/tareas ECS en `document-portal-cluster`
- [ ] Cluster `document-portal-cluster`
- [ ] Repo ECR `document-portal-luiram`
- [ ] Secret `document-portal/api_keys`
- [ ] Log group `/ecs/document-portal-td`
- [ ] SG `ecs-document-portal-sg`

**Budget** `alerta-gasto-cero`: puedes dejarlo activo como alerta.

---

## CLI (solo con usuario con permisos ECS/ECR/Secrets)

Si tienes un usuario con permisos amplios y AWS CLI en PATH:

```powershell
$aws = "C:\Program Files\Amazon\AWSCLIV2\aws.exe"
$r = "us-east-2"
$cluster = "document-portal-cluster"
$service = "document-portal-td-service-pir4vo0a"

& $aws ecs update-service --cluster $cluster --service $service --desired-count 0 --region $r
# Esperar tareas en 0, luego:
& $aws ecs delete-service --cluster $cluster --service $service --force --region $r
& $aws ecs delete-cluster --cluster $cluster --region $r
& $aws ecr delete-repository --repository-name document-portal-luiram --force --region $r
& $aws secretsmanager delete-secret --secret-id document-portal/api_keys --force-delete-without-recovery --region $r
& $aws logs delete-log-group --log-group-name /ecs/document-portal-td --region $r
```

`luiram-cli` **no** tiene permisos ECS; usar consola raíz o ampliar políticas temporalmente.

---

## Después del teardown

- La app sigue disponible **en local** (`uvicorn` / Docker con `.env`)
- CI GitHub (`version_luiram-ci.yaml`) no se ve afectado
- Workflow `aws.yaml` puede seguir desactivado
