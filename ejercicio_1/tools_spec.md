# Especificación de Herramientas - Bot Cobrador

A continuación detallo cada herramienta disponible para el bot, con sus parámetros, salidas esperadas y posibles errores.

---

## 1. validate_identity

**Propósito:** Verificar que la persona en línea es el titular de la deuda.

**Cuándo usar:**
- Después de obtener datos de verificación del interlocutor
- Antes de revelar cualquier información sensible

**Parámetros:**
| Nombre | Tipo | Requerido | Descripción |
|--------|------|-----------|-------------|
| `account_id` | string | Sí | ID de la cuenta del deudor |
| `verification_data` | object | Sí | Datos proporcionados para verificar |
| `verification_data.last_dni_digits` | string | No | Últimos 4 dígitos del DNI |
| `verification_data.birth_date` | string | No | Fecha de nacimiento (YYYY-MM-DD) |
| `verification_data.full_name` | string | No | Nombre completo declarado |

**Salida:**
```json
{
  "verified": true,
  "confidence": 0.95,
  "titular_name": "Juan Pérez",
  "debt_info": {
    "amount": 15000.00,
    "currency": "ARS",
    "concept": "Tarjeta de crédito",
    "company": "Banco XYZ"
  }
}
```

**Errores posibles:**
- `ACCOUNT_NOT_FOUND`: Cuenta no existe
- `VERIFICATION_FAILED`: Datos no coinciden
- `INSUFFICIENT_DATA`: Faltan datos de verificación

---

## 2. normalize_date

**Propósito:** Convertir expresiones de fecha relativas o ambiguas a fechas absolutas ISO 8601.

**Cuándo usar:**
- Cuando el deudor menciona fechas como "mañana", "el viernes", "a fin de mes"
- Siempre antes de validar o registrar una fecha

**Parámetros:**
| Nombre | Tipo | Requerido | Descripción |
|--------|------|-----------|-------------|
| `date_expression` | string | Sí | Expresión de fecha en lenguaje natural |
| `reference_date` | string | No | Fecha de referencia (default: hoy) |

**Salida:**
```json
{
  "original_expression": "el viernes",
  "normalized_date": "2026-02-13",
  "day_of_week": "viernes",
  "human_readable": "viernes 13 de febrero",
  "confidence": 0.98
}
```

**Errores posibles:**
- `UNPARSEABLE_DATE`: No se pudo interpretar la expresión
- `AMBIGUOUS_DATE`: Múltiples interpretaciones posibles

---

## 3. validate_payment_date

**Propósito:** Verificar si una fecha de pago propuesta está dentro del rango permitido (antes de fin de mes).

**Cuándo usar:**
- Después de normalizar una fecha propuesta por el deudor
- Antes de aceptar un compromiso de pago

**Parámetros:**
| Nombre | Tipo | Requerido | Descripción |
|--------|------|-----------|-------------|
| `proposed_date` | string | Sí | Fecha propuesta en formato ISO (YYYY-MM-DD) |
| `current_date` | string | No | Fecha actual (default: hoy) |

**Salida:**
```json
{
  "is_valid": true,
  "proposed_date": "2026-02-25",
  "deadline": "2026-02-28",
  "days_until_deadline": 3,
  "days_from_now": 16
}
```

**Salida cuando es inválida:**
```json
{
  "is_valid": false,
  "proposed_date": "2026-03-15",
  "deadline": "2026-02-28",
  "days_past_deadline": 15,
  "suggested_alternatives": ["2026-02-25", "2026-02-28"]
}
```

---

## 4. register_payment_commitment

**Propósito:** Registrar un compromiso de pago aceptado en el sistema.

**Cuándo usar:**
- Cuando el deudor acepta una fecha válida y un monto
- Solo después de confirmar verbalmente el compromiso

**Parámetros:**
| Nombre | Tipo | Requerido | Descripción |
|--------|------|-----------|-------------|
| `account_id` | string | Sí | ID de la cuenta |
| `commitment_date` | string | Sí | Fecha del compromiso (YYYY-MM-DD) |
| `commitment_amount` | number | Sí | Monto comprometido |
| `payment_method` | string | No | Método de pago acordado |
| `notes` | string | No | Notas adicionales |

**Salida:**
```json
{
  "success": true,
  "commitment_id": "COM-2026-02-09-001",
  "summary": {
    "date": "2026-02-25",
    "amount": 15000.00,
    "account_id": "ACC-12345"
  },
  "reminder_scheduled": true
}
```

**Errores posibles:**
- `INVALID_ACCOUNT`: Cuenta no válida
- `DATE_PAST_DEADLINE`: Fecha fuera de rango
- `DUPLICATE_COMMITMENT`: Ya existe compromiso activo

---

## 5. end_call

**Propósito:** Finalizar la llamada telefónica.

**Cuándo usar:**
- Conversación concluida exitosamente
- El deudor no desea continuar
- Problemas técnicos (silencios prolongados)
- El interlocutor no es el titular

**Parámetros:**
| Nombre | Tipo | Requerido | Descripción |
|--------|------|-----------|-------------|
| `account_id` | string | Sí | ID de la cuenta |
| `reason` | string | Sí | Motivo de finalización |
| `outcome` | string | Sí | Resultado: `success`, `no_commitment`, `wrong_person`, `no_response`, `requested_no_contact` |
| `notes` | string | No | Notas adicionales |
| `schedule_callback` | boolean | No | Programar rellamada |
| `callback_datetime` | string | No | Fecha/hora para rellamada |

**Valores válidos para `reason`:**
- `commitment_obtained`: Se obtuvo compromiso de pago
- `no_answer`: Sin respuesta/silencio
- `wrong_person`: No es el titular
- `refused`: El deudor se negó a hablar
- `requested_no_contact`: Solicitó no ser contactado
- `technical_issue`: Problema técnico
- `transferred`: Derivado a agente (llamar antes de end_call)

**Salida:**
```json
{
  "call_ended": true,
  "call_id": "CALL-2026-02-09-001",
  "duration_seconds": 245,
  "outcome": "success",
  "callback_scheduled": false
}
```

---

## 6. transfer_to_agent

**Propósito:** Transferir la llamada a un agente humano.

**Cuándo usar:**
- Situación compleja que requiere intervención humana
- Deudor hostil o emocionalmente alterado
- Máximo de intentos alcanzado (verificación o negociación)
- Solicitud explícita del deudor

**Parámetros:**
| Nombre | Tipo | Requerido | Descripción |
|--------|------|-----------|-------------|
| `account_id` | string | Sí | ID de la cuenta |
| `reason` | string | Sí | Motivo de la transferencia |
| `priority` | string | No | Prioridad: `low`, `medium`, `high` |
| `context_summary` | string | Sí | Resumen de la conversación para el agente |

**Valores válidos para `reason`:**
- `verification_failed`: No se pudo verificar identidad
- `negotiation_stalled`: Negociación estancada
- `customer_request`: El cliente solicitó hablar con humano
- `hostile_behavior`: Comportamiento hostil
- `complex_situation`: Situación compleja
- `payment_arrangement`: Arreglo de pago especial

**Salida:**
```json
{
  "transfer_initiated": true,
  "queue_position": 3,
  "estimated_wait_seconds": 45,
  "agent_briefed": true,
  "handoff_message": "Conectando con un especialista..."
}
```

---

## Diagrama de Flujo de Herramientas

```
┌─────────────────┐
│  Inicio Llamada │
└────────┬────────┘
         │
         ▼
┌─────────────────┐    ┌──────────────────┐
│ validate_identity├───►│ NO: end_call o   │
└────────┬────────┘    │ transfer_to_agent│
         │ SÍ          └──────────────────┘
         ▼
┌─────────────────┐
│ Negociación     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ normalize_date  │◄── Fecha ambigua
└────────┬────────┘
         │
         ▼
┌─────────────────────┐
│ validate_payment_date│
└────────┬────────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
 VÁLIDA    INVÁLIDA
    │         │
    ▼         ▼
┌────────────────────┐  ┌────────────────┐
│register_payment_   │  │ Reconducir     │
│commitment          │  │ (volver arriba)│
└────────┬───────────┘  └────────────────┘
         │
         ▼
┌─────────────────┐
│    end_call     │
└─────────────────┘
```
