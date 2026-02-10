# Challenge: AI Agent Designer - Bot de Cobranzas por Voz

## Autor
**IVAN YUNGBLUT** — Challenge técnico para posición de AI Agent Designer.

---

## Estructura del Proyecto

```
challenge/
├── README.md                      # Este archivo - índice y navegación
├── ejercicio_1/
│   ├── system_prompt.md           # Prompt principal del bot
│   ├── tools.py                   # Implementación de herramientas (Python)
│   └── tools_spec.md              # Especificación detallada de herramientas
├── ejercicio_2/
│   └── orchestration_design.md    # Documento de diseño y orquestación
├── ai_models.md                   # Justificación de selección de modelos
└── mejoras.md                     # Mejoras opcionales identificadas
```

---

## Índice de Entregables

### Ejercicio 1: Bot Cobrador (Voice)
| Archivo | Descripción |
|---------|-------------|
| [system_prompt.md](./ejercicio_1/system_prompt.md) | Prompt principal del bot con instrucciones completas |
| [tools.py](./ejercicio_1/tools.py) | Código Python de las herramientas (stubs funcionales) |
| [tools_spec.md](./ejercicio_1/tools_spec.md) | Especificación formal de cada herramienta |

### Ejercicio 2: Diseño y Orquestación
| Archivo | Descripción |
|---------|-------------|
| [orchestration_design.md](./ejercicio_2/orchestration_design.md) | Documento de decisiones de diseño (1-2 páginas) |

### Modelos de IA
| Archivo | Descripción |
|---------|-------------|
| [ai_models.md](./ai_models.md) | Análisis y justificación de modelos |

### Extras
| Archivo | Descripción |
|---------|-------------|
| [mejoras.md](./mejoras.md) | Mejoras identificadas pero no implementadas |

---

## Decisión Principal de Diseño

**Un único agente con herramientas especializadas**, justificado por:

1. **Latencia**: Crítico en voice, un solo agente minimiza round-trips
2. **Coherencia**: Estado conversacional unificado
3. **Simplicidad**: La complejidad del problema no amerita multi-agente

---

## Herramientas Definidas

| Herramienta | Propósito |
|-------------|-----------|
| `validate_identity` | Verificar titularidad del deudor |
| `normalize_date` | Convertir "mañana", "viernes" a fechas ISO |
| `validate_payment_date` | Verificar si fecha está antes de fin de mes |
| `register_payment_commitment` | Registrar compromiso de pago en sistema |
| `end_call` | Finalizar la llamada |
| `transfer_to_agent` | Derivar a agente humano |

---

## Cómo Navegar este Challenge

1. **Empezar por**: [system_prompt.md](./ejercicio_1/system_prompt.md) - el corazón del bot
2. **Entender las herramientas**: [tools_spec.md](./ejercicio_1/tools_spec.md) + [tools.py](./ejercicio_1/tools.py)
3. **Comprender el diseño**: [orchestration_design.md](./ejercicio_2/orchestration_design.md)
4. **Justificación de modelos**: [ai_models.md](./ai_models.md)
