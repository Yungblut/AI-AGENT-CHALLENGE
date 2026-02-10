# Modelos de IA: Análisis y Justificación

## Introducción

A continuación analizo los criterios que considero clave para seleccionar el modelo de IA del bot de cobranzas por voz.

---

## Pipeline de Voz

Un bot de voz no es solo un LLM. El pipeline completo tiene tres componentes que operan en secuencia:

```
Voz del usuario → [STT] → texto → [LLM] → texto → [TTS] → Voz del bot
```

1. **STT (Speech-to-Text)**: transcribe la voz del usuario a texto. Opciones como Whisper, Deepgram o Google Speech-to-Text. Se prioriza baja latencia y buena precisión en español.
2. **LLM (modelo de lenguaje)**: el cerebro del sistema. Recibe el texto transcripto, decide qué responder y cuándo invocar herramientas. Es el componente que analizo en detalle en este documento.
3. **TTS (Text-to-Speech)**: sintetiza la respuesta del bot en audio. Opciones como ElevenLabs, OpenAI TTS o Google TTS. Se busca voz natural y baja latencia.

La latencia total percibida por el usuario es la suma de los tres componentes. Por eso, cada milisegundo que se ahorra en el LLM (streaming, time-to-first-token bajo) impacta directamente en la experiencia.

---

## 1. Criterios de Selección

### 1.1 Latencia

**Prioridad: CRÍTICA** ⚡

En un contexto de voz en tiempo real:
- **Tiempo de respuesta objetivo**: < 500ms end-to-end
- **Percepción humana**: Pausas > 1s se perciben como "el bot está pensando"
- **Experiencia degradada**: > 2s rompe el flujo conversacional

**Implicación**: Se requiere un modelo optimizado para **streaming** con:
- Time-to-first-token bajo
- Generación de tokens consistente
- Posibilidad de cancelación mid-response (barge-in)

### 1.2 Adherencia a Instrucciones

**Prioridad: ALTA** 📋

El bot tiene reglas estrictas:
- NO revelar información antes de verificar identidad
- NO aceptar fechas posteriores a fin de mes
- SIEMPRE finalizar o derivar correctamente

**Implicación**: Se requiere un modelo con:
- Alta capacidad de seguir system prompts complejos
- Baja tendencia a "alucinar" o inventar información
- Respeto estricto por restricciones negativas ("no hagas X")

### 1.3 Capacidad de Function Calling

**Prioridad: ALTA** 🔧

El bot usa 6 herramientas que deben invocarse correctamente:
- Parámetros correctos
- Momento adecuado de invocación
- Manejo de respuestas de herramientas

**Implicación**: Se requiere un modelo con:
- Function calling nativo (no emulado por prompt)
- Soporte para JSON schema
- Capacidad de invocar múltiples herramientas en secuencia

### 1.4 Estabilidad en Producción

**Prioridad: ALTA** 🏭

Un sistema de cobranzas opera 24/7:
- Miles de llamadas diarias
- SLA de disponibilidad
- Consistencia en respuestas

**Implicación**: Se requiere:
- API con SLA de uptime (99.9%+)
- Rate limits adecuados al volumen
- Latency SLA garantizado

### 1.5 Costos

**Prioridad: MEDIA** 💰

El costo por llamada impacta directamente en el ROI:
- Llamadas de ~3-5 minutos promedio
- Miles de llamadas diarias
- Múltiples turns por llamada

**Implicación**: Considerar:
- Costo por token de entrada vs salida
- Modelos más pequeños para tareas simples
- Caching de respuestas cuando sea posible

---

## 2. Estrategia de Modelos

### Opción A: Modelo Único

```
┌─────────────────────────────────────┐
│         MODELO PRINCIPAL            │
│   (Alta capacidad, bajo latencia)   │
│                                     │
│  - Verificación de identidad        │
│  - Negociación                      │
│  - Manejo de herramientas           │
│  - Cierre                           │
└─────────────────────────────────────┘
```

**Ventajas**:
- Arquitectura simple
- Sin overhead de orquestación
- Contexto unificado

**Desventajas**:
- Mayor costo si se usa modelo premium
- Mismo modelo para tareas simples y complejas

**Recomendado cuando**: El volumen de llamadas es bajo/medio y la simplicidad operacional es prioritaria.

### Opción B: Modelo por Etapa (Recomendada)

```
┌─────────────────────────────────────┐
│          FASE 1: VERIFICACIÓN       │
│     Modelo Rápido y Económico       │
│     (Baja complejidad)              │
└─────────────────┬───────────────────┘
                  │ Identidad verificada
                  ▼
┌─────────────────────────────────────┐
│          FASE 2: NEGOCIACIÓN        │
│     Modelo Principal                │
│     (Alta capacidad)                │
└─────────────────┬───────────────────┘
                  │ Compromiso o derivación
                  ▼
┌─────────────────────────────────────┐
│          FASE 3: CIERRE             │
│     Modelo Rápido y Económico       │
│     (Scripted, baja variabilidad)   │
└─────────────────────────────────────┘
```

**Ventajas**:
- Optimización de costos (modelo económico para fases simples)
- Modelo premium solo para negociación (fase crítica)
- Performance optimizada por etapa

**Desventajas**:
- Mayor complejidad de orquestación
- Necesidad de transferir contexto entre modelos
- Potencial latencia en transiciones

**Recomendado cuando**: Alto volumen de llamadas donde la optimización de costos es importante.

---

## 3. Características Técnicas Requeridas

### Para Modelo Principal (Negociación)

| Característica | Requerimiento |
|----------------|---------------|
| Tokens de contexto | >= 32K |
| Time-to-first-token | < 200ms |
| Function calling | Nativo |
| Streaming | Sí |
| Idioma español | Fluido, modismos locales |
| Temperatura recomendada | 0.3-0.5 (consistente pero natural) |

### Para Modelo Secundario (Verificación/Cierre)

| Característica | Requerimiento |
|----------------|---------------|
| Tokens de contexto | >= 8K |
| Time-to-first-token | < 100ms |
| Function calling | Nativo o emulado |
| Streaming | Preferible |
| Idioma español | Básico |
| Temperatura recomendada | 0.1-0.3 (muy consistente) |

---

## 4. Consideraciones de Producción

### 4.1 Fallback Strategy

```python
# Pseudo-código de fallback
async def get_response(prompt, tools):
    try:
        return await primary_model.chat(prompt, tools, timeout=2000)
    except TimeoutError:
        return await fallback_model.chat(prompt, tools)
    except RateLimitError:
        queue_for_retry()
        return SCRIPTED_HOLD_RESPONSE
    except APIError:
        return transfer_to_agent("technical_issue")
```

### 4.2 Caching

- **Cache de respuestas de herramientas**: Validaciones de fecha pueden cachearse
- **Cache de frases comunes**: Saludos, despedidas, confirmaciones
- **Pre-generación de audio**: Para respuestas predecibles

### 4.3 Monitoreo

Métricas clave a monitorear:
- Latencia P50, P90, P99
- Tasa de function calling correcto
- Tasa de violación de instrucciones
- Costo por llamada exitosa
- Tasa de conversión (compromiso vs no-compromiso)

---

## 5. Recomendación Final

**Mi elección**: para este bot de cobranzas por voz, elijo un **LLM con function calling nativo, optimizado para streaming y baja latencia**. La razón principal es que el canal de voz no tolera demoras: necesito un modelo que empiece a generar tokens en menos de 200ms y que pueda invocar herramientas de forma estructurada (no emulada por prompt). Además, necesito que sea altamente adherente a instrucciones, porque el bot tiene reglas de seguridad que no puede romper bajo ninguna circunstancia (no revelar datos sin verificar identidad). Por último, debe manejar español con fluidez y naturalidad, incluyendo modismos regionales.

No elijo modelos pequeños o de código abierto como modelo principal porque, en mi experiencia, tienden a ser menos confiables en el cumplimiento estricto de restricciones negativas ("nunca hagas X") y en function calling complejo con múltiples herramientas.

### Para MVP / Bajo Volumen
**Modelo único de alta capacidad** con:
- Function calling nativo
- Baja latencia (streaming)
- Buena adherencia a instrucciones
- Soporte español nativo

### Para Producción a Escala
**Arquitectura de modelo por etapa** donde:
- Fases 1 y 3: Modelo económico y rápido
- Fase 2: Modelo premium con máxima capacidad de razonamiento
- Gateway inteligente para routing
- Sistema de fallback robusto

### Trade-off Principal

| Factor | Modelo Único | Modelo por Etapa |
|--------|--------------|------------------|
| Simplicidad | Alta | Media |
| Costo (alto volumen) | Elevado | Optimizado |
| Performance óptima | Media | Alta |
| Time-to-market | Rápido | Más lento |

---

## Cierre

En mi criterio, los tres factores que más pesan para elegir el modelo son:

1. **Latencia** — en voice no hay margen, el usuario espera respuesta inmediata
2. **Adherencia a instrucciones** — el bot tiene reglas estrictas que no puede romper
3. **Function calling nativo** — sin esto, la arquitectura de herramientas no funciona

El costo y la complejidad operativa importan para escalar, pero no deberían condicionar la elección inicial del modelo.
