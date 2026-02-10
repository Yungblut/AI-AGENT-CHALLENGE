# Ejercicio 2: Decisiones de Diseño y Orquestación

## Introducción

En este documento explico cómo pensé la orquestación del bot cobrador, qué decisiones de arquitectura tomé, y bajo qué reglas opera en producción.

---

## 1. Arquitectura: Un Único Agente

### Decisión
Se optó por **un único agente con múltiples herramientas** en lugar de una arquitectura multi-agente.

### Justificación

| Criterio | Un Agente | Multi-Agente |
|----------|-----------|--------------|
| **Latencia** | ✅ Mínima (1 LLM call) | ❌ Alta (múltiples calls) |
| **Coherencia** | ✅ Contexto unificado | ⚠️ Requiere sincronización |
| **Complejidad** | ✅ Simple de mantener | ❌ Mayor complejidad |
| **Voice real-time** | ✅ Compatible | ⚠️ Problemático |

En un contexto de **voz en tiempo real**, cada milisegundo cuenta. La orquestación entre múltiples agentes introduciría latencia inaceptable para una experiencia conversacional fluida.

### Cómo se resuelve la complejidad
En lugar de delegar a otros agentes, la complejidad se maneja mediante:
1. **Fases implícitas en el prompt** (VERIFICACIÓN → NEGOCIACIÓN → CIERRE)
2. **Herramientas especializadas** para lógica determinística
3. **Contadores de intentos** para prevenir loops

---

## 2. Transición Conversación → Acción

### Criterio General
Las herramientas se invocan cuando:
- Se requiere **validación externa** (identidad, fechas)
- Se debe **persistir información** (compromisos)
- Se llegó a un **punto de decisión binario** (fin de llamada, transferir)

### Cuándo usar solo conversación
- Explicar condiciones de pago
- Manejar objeciones emocionales
- Negociar montos o condiciones
- Aclarar dudas del deudor

### Cuándo usar herramientas

| Situación | Herramienta | Justificación |
|-----------|-------------|---------------|
| Deudor proporciona DNI/fecha nacimiento | `validate_identity` | Verificación contra DB es determinista |
| Deudor dice "el viernes" | `normalize_date` | NLP de fechas es propenso a errores |
| Fecha convertida a ISO | `validate_payment_date` | Regla de negocio determinista |
| Deudor acepta fecha/monto | `register_payment_commitment` | Persistencia crítica |
| Conversación terminada | `end_call` | Cierre formal requerido |
| Situación compleja | `transfer_to_agent` | Escalamiento necesario |

---

## 3. Verificación de Titularidad

### Criterio de "titularidad suficiente"
La titularidad se considera **verificada** cuando:

```
confidence >= 0.90 AND (
    last_dni_digits_match OR 
    birth_date_match OR
    (full_name_match AND secondary_data_match)
)
```

### Datos de verificación (por prioridad)
1. **Últimos 4 dígitos del DNI** (más confiable)
2. **Fecha de nacimiento** (confiable)
3. **Nombre completo + dato secundario** (menos confiable)

### Flujo de verificación

```
┌─────────────────────────────────────────┐
│ "¿Con quién hablo?"                     │
└─────────────────┬───────────────────────┘
                  │
                  ▼
         ┌───────────────┐
         │ ¿Es el titular│
         │ declarado?    │
         └───────┬───────┘
                 │
        ┌────────┴────────┐
        │ SÍ              │ NO
        ▼                 ▼
┌───────────────┐  ┌──────────────────┐
│ Solicitar DNI │  │ "¿Cuándo lo      │
│ o fecha nac.  │  │  puedo contactar │
└───────┬───────┘  │  ?"              │
        │          └────────┬─────────┘
        ▼                   │
┌───────────────┐           ▼
│validate_      │    ┌──────────────┐
│identity()     │    │ end_call()   │
└───────┬───────┘    │ sin revelar  │
        │            │ información  │
   ┌────┴────┐       └──────────────┘
   │         │
PASS      FAIL
   │         │
   ▼         ▼
Revelar   Reintentar (max 3)
deuda     → transfer_to_agent
```

---

## 4. Reglas de Finalización y Derivación

### Finalización automática (`end_call`)

| Condición | Resultado | Programar callback |
|-----------|-----------|-------------------|
| Compromiso registrado | `success` | No |
| 3+ silencios prolongados | `no_response` | Sí (horario alternativo) |
| No es el titular | `wrong_person` | Sí (con horario sugerido) |
| Solicita no ser contactado | `requested_no_contact` | No (registrar preferencia) |

### Derivación a humano (`transfer_to_agent`)

| Condición | Prioridad |
|-----------|-----------|
| 3 verificaciones fallidas | MEDIUM |
| 3 negociaciones sin avance | MEDIUM |
| Cliente solicita hablar con humano | HIGH |
| Comportamiento hostil/agresivo | HIGH |
| Situación legal mencionada | HIGH |
| Disputa del monto adeudado | MEDIUM |

---

## 5. Prevención de Loops y Comportamientos No Deseados

### Contadores con límites estrictos

```python
MAX_IDENTITY_ATTEMPTS = 3      # Verificaciones de identidad
MAX_NEGOTIATION_ROUNDS = 3     # Rondas de negociación
MAX_SILENCE_COUNT = 3          # Silencios prolongados
MAX_DATE_REJECTIONS = 2        # Fechas rechazadas consecutivas
```

### Reglas de escape

1. **Al alcanzar cualquier límite** → `transfer_to_agent` automático
2. **Loop de fechas detectado** (misma fecha propuesta 2+ veces) → Ofrecer alternativa directa
3. **Repetición de evasivas** → Cambiar enfoque de negociación antes de escalar

### Detección de loops conversacionales

El modelo debe monitorear patrones como:
- Respuestas idénticas del deudor en turnos consecutivos
- Volver a preguntar algo ya respondido
- Proponer fechas ya rechazadas

**Acción**: Reconocer el patrón, cambiar enfoque, o derivar si persiste.

---

## 6. Gestión de Estado y Contexto

### Estado mínimo a preservar

```json
{
  "call_id": "CALL-2026-02-09-001",
  "account_id": "ACC-12345",
  "phase": "NEGOTIATION",
  "identity_verified": true,
  "titular_name": "Juan Pérez",
  "debt": {
    "amount": 15000.00,
    "company": "Banco XYZ"
  },
  "counters": {
    "identity_attempts": 1,
    "negotiation_rounds": 2,
    "silence_count": 0,
    "date_rejections": 1
  },
  "proposed_dates": ["2026-03-15"],
  "current_negotiation": {
    "proposed_amount": null,
    "proposed_date": null
  }
}
```

### Consistencia del contexto

- El estado se actualiza **después de cada herramienta**
- El estado se incluye en el **system prompt** o como **contexto del usuario**
- En caso de transferencia, el `context_summary` incluye el estado relevante

---

## 7. Manejo Específico de Voice

### Tiempos de respuesta
- **Objetivo**: < 500ms para respuestas conversacionales
- **Tolerancia**: Hasta 2s para ejecución de herramientas

### Silencios
- **5s**: Prompt de verificación ("¿Sigue ahí?")
- **10s**: Segundo prompt ("¿Me escucha?")
- **15s**: Finalizar llamada con callback programado

### Interrupción (barge-in)
El sistema debe poder detectar cuando el usuario interrumpe y:
1. Detener la generación de audio
2. Procesar la nueva entrada
3. Responder coherentemente

---

## 8. Ejemplo de Flujo Completo

```
BOT: "Buenos días, estoy llamando para comunicarme con Juan Pérez. 
      ¿Con quién tengo el gusto?"

USUARIO: "Sí, soy yo"

BOT: "Perfecto, Juan. Para verificar, ¿podría confirmarme 
      los últimos 4 dígitos de su DNI?"

USUARIO: "4567"

[TOOL: validate_identity] → verified: true

BOT: "Gracias, Juan. Le llamo de Banco XYZ respecto a 
      una cuenta pendiente por $15,000. El objetivo de esta 
      llamada es encontrar una solución. ¿Cuándo podría 
      regularizar este monto?"

USUARIO: "Puedo pagar a fin de mes"

[TOOL: normalize_date("fin de mes")] → 2026-02-28

[TOOL: validate_payment_date("2026-02-28")] → is_valid: true

BOT: "Perfecto. ¿Confirmo el compromiso de pago por $15,000 
      para el 28 de febrero?"

USUARIO: "Sí, confirmo"

[TOOL: register_payment_commitment] → success: true

BOT: "Excelente, Juan. Queda registrado. Recibirá un 
      recordatorio el día 27. ¿Hay algo más en lo que 
      pueda ayudarle?"

USUARIO: "No, gracias"

[TOOL: end_call(outcome="success")] → call_ended: true

BOT: "Gracias por su tiempo. Que tenga un buen día."
```

---

## Cierre

El diseño prioriza:
1. **Latencia mínima** — crítico para voice
2. **Seguridad de datos** — verificación antes de revelar
3. **Robustez** — prevención de loops, límites claros
4. **Escalabilidad** — transferencia fluida a humanos

La arquitectura de un solo agente con herramientas especializadas permite mantener la simplicidad sin sacrificar funcionalidad. La lógica determinista se delega a código solo cuando es estrictamente necesario.
