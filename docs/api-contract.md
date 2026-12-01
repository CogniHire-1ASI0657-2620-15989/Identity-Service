# Contrato de API — Identity Service

Documentación de los endpoints HTTP expuestos por `app/interfaces/rest/controller/`. Todos los endpoints devuelven y reciben JSON. Los endpoints protegidos requieren el header `Authorization: Bearer <token>` (JWT emitido por `/api/v1/auth/login` o `/api/v1/auth/register`).

## Autenticación — `/api/v1/auth`

### POST `/api/v1/auth/register`

Registra un usuario nuevo, validando su identidad contra RENIEC.

**Request**

```json
{
  "dni": "12345678",
  "first_name": "Ana",
  "first_last_name": "Pérez",
  "second_last_name": "Gómez",
  "email": "ana.perez@example.com",
  "password": "secreto123",
  "segment": "practicante",
  "city": "Lima",
  "country": "Perú"
}
```

- `segment`: `"practicante"` o `"trabajador"`.
- `city` / `country`: opcionales.

**Response `201 Created`**

```json
{
  "access_token": "<jwt>",
  "token_type": "bearer",
  "user": { "...": "ver UserResource" }
}
```

**Errores**

| Código | Causa |
|---|---|
| 400 | Datos de registro inválidos |
| 409 | El email ya está registrado |
| 422 | Los datos de identidad no pudieron ser validados contra RENIEC |
| 503 | El servicio de validación de identidad (RENIEC) no está disponible |

---

### POST `/api/v1/auth/login`

**Request**

```json
{
  "email": "ana.perez@example.com",
  "password": "secreto123"
}
```

**Response `200 OK`** — mismo shape que `register` (`AuthResource`).

**Errores**

| Código | Causa |
|---|---|
| 401 | Credenciales inválidas |

---

### POST `/api/v1/auth/password-recovery`

Solicita un token de recuperación de contraseña.

**Request**

```json
{ "email": "ana.perez@example.com" }
```

**Response `200 OK`**

```json
{
  "message": "Si el correo existe, se ha generado un token de recuperación.",
  "token": "<token o null>"
}
```

Por diseño, no revela si el email existe o no.

---

### POST `/api/v1/auth/password-reset`

**Request**

```json
{
  "token": "<token recibido>",
  "new_password": "nuevoSecreto123"
}
```

**Response `204 No Content`**

**Errores**

| Código | Causa |
|---|---|
| 400 | Token inválido, expirado, o nueva contraseña inválida |

---

## Perfil — `/api/v1/profile` (requiere autenticación)

### GET `/api/v1/profile/me`

Devuelve el perfil del usuario autenticado (`UserResource`).

**Response `200 OK`**

```json
{
  "id": 1,
  "name": "Ana Pérez",
  "email": "ana.perez@example.com",
  "segment": "practicante",
  "city": "Lima",
  "country": "Perú",
  "target_position": "Backend Developer",
  "expected_city": "Lima",
  "expected_country": "Perú",
  "work_modality": "remoto",
  "hard_skills": [{ "name": "Python", "level": "avanzado" }],
  "soft_skills": [{ "name": "Comunicación", "level": "intermedio" }],
  "education": [{ "id": "uuid", "degree": "...", "institution": "...", "field_of_study": "...", "start_year": 2018, "end_year": 2023 }],
  "experience": [{ "position": "...", "company": "...", "description": "...", "start_date": "2023-01", "end_date": "2024-01", "current": false }],
  "languages": [{ "name": "Inglés", "level": "B2" }],
  "professional_summary": "...",
  "created_at": "2026-01-01T00:00:00Z"
}
```

**Errores**: `404` si el usuario no existe.

---

### PUT `/api/v1/profile/me`

Actualiza campos del perfil (`UpdateProfileResource`). Todos los campos son opcionales; solo se actualizan los enviados.

**Request** (ejemplo parcial)

```json
{
  "target_position": "Backend Developer",
  "work_modality": "hibrido",
  "professional_summary": "..."
}
```

- `work_modality`: `remoto` | `hibrido` | `presencial`.

**Response `200 OK`**: `UserResource` actualizado.

**Errores**: `400` si algún valor es inválido.

---

### PUT `/api/v1/profile/me/password`

**Request**

```json
{
  "current_password": "secreto123",
  "new_password": "nuevoSecreto123"
}
```

**Response `200 OK`**: `UserResource`.

**Errores**: `400` si la contraseña actual es incorrecta o la nueva no cumple el formato.

---

### POST `/api/v1/profile/me/skills/{skill_type}`

`skill_type`: `hard` | `soft`.

**Request**

```json
{ "name": "Python", "level": "avanzado" }
```

**Response `200 OK`**: `UserResource`.

**Errores**: `400` si la habilidad ya existe o el tipo es inválido.

---

### PUT `/api/v1/profile/me/skills/{skill_type}/{skill_name}`

**Request**: igual a `SkillResource` (`name`, `level`).

**Response `200 OK`**: `UserResource`.

**Errores**: `400` si la habilidad no existe.

---

### DELETE `/api/v1/profile/me/skills/{skill_type}/{skill_name}`

**Response `200 OK`**: `UserResource` sin la habilidad eliminada.

**Errores**: `400` si la habilidad no existe.

---

### POST `/api/v1/profile/me/experience`

**Request**

```json
{
  "company": "Acme",
  "position": "Backend Developer",
  "start_date": "2023-01",
  "end_date": "2024-01"
}
```

- `start_date` / `end_date`: formato `YYYY-MM`.

**Response `201 Created`**: `UserResource`.

**Errores**: `400` si falta empresa/puesto o `end_date` es anterior a `start_date`.

---

### POST `/api/v1/profile/me/education`

**Request**

```json
{
  "degree": "Ingeniería de Software",
  "institution": "Universidad X",
  "field_of_study": "Software",
  "start_year": 2018,
  "end_year": 2023
}
```

**Response `201 Created`**: `UserResource`.

**Errores**: `400` si no se incluye al menos uno de `degree`/`institution`/`field_of_study`, o `start_year` > `end_year`.

---

### PUT `/api/v1/profile/me/education/{education_id}`

**Request**: igual a `EducationInputResource`.

**Response `200 OK`**: `UserResource`.

**Errores**: `400` si la formación no existe o los datos son inválidos.

---

### DELETE `/api/v1/profile/me/education/{education_id}`

**Response `200 OK`**: `UserResource` sin la formación eliminada.

**Errores**: `400` si la formación no existe.

---

## Interno — `/api/v1/internal` (consumo entre servicios)

### GET `/api/v1/internal/users/{user_id}/job-profile`

Devuelve el perfil profesional de un usuario para otros servicios internos (`JobProfileResource`).

**Response `200 OK`**

```json
{
  "id": 1,
  "name": "Ana Pérez",
  "segment": "practicante",
  "target_position": "Backend Developer",
  "expected_city": "Lima",
  "expected_country": "Perú",
  "work_modality": "remoto",
  "hard_skills": [{ "name": "Python", "level": "avanzado" }],
  "soft_skills": [],
  "education": [],
  "experience": [],
  "languages": [],
  "professional_summary": "..."
}
```

**Errores**: `404` si el usuario no existe.

---

### POST `/api/v1/internal/users/{user_id}/verified-hard-skills`

Marca/asegura una hard skill como verificada (confirmada por un certificado aprobado en un flujo interno de confianza).

**Request**

```json
{ "name": "Python" }
```

**Response `204 No Content`**

**Errores**: `404` si el usuario no existe.
