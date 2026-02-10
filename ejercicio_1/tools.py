"""
Herramientas para Bot Cobrador de Deudas (Voice)
================================================

Este módulo contiene las implementaciones (stubs) de las herramientas
utilizadas por el agente de cobranzas telefónico.

Autor: Challenge AI Agent Designer
Fecha: 2026-02-09
"""

from datetime import datetime, timedelta
from typing import Optional
from dataclasses import dataclass
from enum import Enum
import calendar


# =============================================================================
# TIPOS Y ENUMS
# =============================================================================

class CallOutcome(Enum):
    """Posibles resultados de una llamada."""
    SUCCESS = "success"
    NO_COMMITMENT = "no_commitment"
    WRONG_PERSON = "wrong_person"
    NO_RESPONSE = "no_response"
    REQUESTED_NO_CONTACT = "requested_no_contact"


class TransferReason(Enum):
    """Razones para transferir a agente humano."""
    VERIFICATION_FAILED = "verification_failed"
    NEGOTIATION_STALLED = "negotiation_stalled"
    CUSTOMER_REQUEST = "customer_request"
    HOSTILE_BEHAVIOR = "hostile_behavior"
    COMPLEX_SITUATION = "complex_situation"
    PAYMENT_ARRANGEMENT = "payment_arrangement"


class Priority(Enum):
    """Niveles de prioridad para transferencias."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class VerificationData:
    """Datos para verificar identidad del titular."""
    last_dni_digits: Optional[str] = None
    birth_date: Optional[str] = None
    full_name: Optional[str] = None


@dataclass
class DebtInfo:
    """Información de la deuda."""
    amount: float
    currency: str
    concept: str
    company: str


# =============================================================================
# HERRAMIENTA 1: validate_identity
# =============================================================================

def validate_identity(
    account_id: str,
    verification_data: VerificationData
) -> dict:
    """
    Verifica que la persona en línea es el titular de la deuda.
    
    Esta herramienta consulta el sistema de cuentas para validar
    los datos proporcionados por el interlocutor contra los datos
    registrados del titular.
    
    Args:
        account_id: Identificador único de la cuenta del deudor.
        verification_data: Objeto con datos de verificación proporcionados.
            - last_dni_digits: Últimos 4 dígitos del DNI
            - birth_date: Fecha de nacimiento en formato YYYY-MM-DD
            - full_name: Nombre completo declarado
    
    Returns:
        dict: Resultado de la verificación con estructura:
            - verified (bool): Si la identidad fue verificada
            - confidence (float): Nivel de confianza (0.0 a 1.0)
            - titular_name (str): Nombre del titular
            - debt_info (dict): Información de la deuda (solo si verified=True)
    
    Raises:
        AccountNotFoundError: Si la cuenta no existe
        VerificationError: Si los datos no coinciden
        InsufficientDataError: Si faltan datos requeridos
    
    Example:
        >>> result = validate_identity(
        ...     account_id="ACC-12345",
        ...     verification_data=VerificationData(
        ...         last_dni_digits="4567",
        ...         birth_date="1985-03-15"
        ...     )
        ... )
        >>> result["verified"]
        True
    """
    # STUB: En producción, consultar base de datos de cuentas
    
    # Simulación de verificación exitosa
    if verification_data.last_dni_digits or verification_data.birth_date:
        return {
            "verified": True,
            "confidence": 0.95,
            "titular_name": "Juan Pérez",  # Se obtendría de la DB
            "debt_info": {
                "amount": 15000.00,
                "currency": "ARS",
                "concept": "Tarjeta de crédito",
                "company": "Banco XYZ"
            }
        }
    
    return {
        "verified": False,
        "confidence": 0.0,
        "error": "INSUFFICIENT_DATA",
        "message": "Se requieren más datos para verificar la identidad"
    }


# =============================================================================
# HERRAMIENTA 2: normalize_date
# =============================================================================

def normalize_date(
    date_expression: str,
    reference_date: Optional[str] = None
) -> dict:
    """
    Convierte expresiones de fecha en lenguaje natural a fechas ISO 8601.
    
    Interpreta expresiones relativas como "mañana", "el viernes", 
    "a fin de mes", "la semana que viene" y las convierte a fechas
    absolutas basándose en una fecha de referencia.
    
    Args:
        date_expression: Expresión de fecha en lenguaje natural.
            Ejemplos: "mañana", "el viernes", "fin de mes", 
                      "la próxima semana", "el día 25"
        reference_date: Fecha de referencia en formato YYYY-MM-DD.
            Si no se proporciona, se usa la fecha actual.
    
    Returns:
        dict: Fecha normalizada con estructura:
            - original_expression (str): Expresión original
            - normalized_date (str): Fecha en formato YYYY-MM-DD
            - day_of_week (str): Día de la semana en español
            - human_readable (str): Formato legible para confirmar
            - confidence (float): Confianza en la interpretación
    
    Raises:
        UnparseableDateError: Si no se puede interpretar la expresión
        AmbiguousDateError: Si hay múltiples interpretaciones posibles
    
    Example:
        >>> result = normalize_date("el viernes", "2026-02-09")
        >>> result["normalized_date"]
        "2026-02-13"
    """
    # STUB: En producción, usar librería NLP como dateparser o spaCy
    
    if reference_date:
        ref = datetime.strptime(reference_date, "%Y-%m-%d")
    else:
        ref = datetime.now()
    
    date_expression_lower = date_expression.lower().strip()
    
    # Mapeo de expresiones comunes
    days_spanish = {
        "lunes": 0, "martes": 1, "miércoles": 2, "miercoles": 2,
        "jueves": 3, "viernes": 4, "sábado": 5, "sabado": 5, "domingo": 6
    }
    
    day_names_spanish = ["lunes", "martes", "miércoles", "jueves", 
                         "viernes", "sábado", "domingo"]
    
    months_spanish = ["enero", "febrero", "marzo", "abril", "mayo", "junio",
                      "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
    
    result_date = None
    confidence = 0.95
    
    # Mañana
    if date_expression_lower in ["mañana", "manana"]:
        result_date = ref + timedelta(days=1)
    
    # Pasado mañana
    elif "pasado mañana" in date_expression_lower:
        result_date = ref + timedelta(days=2)
    
    # Fin de mes
    elif "fin de mes" in date_expression_lower or "a fin de mes" in date_expression_lower:
        last_day = calendar.monthrange(ref.year, ref.month)[1]
        result_date = ref.replace(day=last_day)
    
    # Día de la semana (el viernes, el lunes, etc.)
    else:
        for day_name, day_num in days_spanish.items():
            if day_name in date_expression_lower:
                days_ahead = day_num - ref.weekday()
                if days_ahead <= 0:
                    days_ahead += 7
                result_date = ref + timedelta(days=days_ahead)
                break
    
    # La semana que viene
    if result_date is None and "semana que viene" in date_expression_lower:
        result_date = ref + timedelta(days=7)
        confidence = 0.85  # Menos preciso
    
    # No se pudo parsear
    if result_date is None:
        return {
            "error": "UNPARSEABLE_DATE",
            "original_expression": date_expression,
            "message": f"No se pudo interpretar la expresión: '{date_expression}'"
        }
    
    day_of_week = day_names_spanish[result_date.weekday()]
    
    return {
        "original_expression": date_expression,
        "normalized_date": result_date.strftime("%Y-%m-%d"),
        "day_of_week": day_of_week,
        "human_readable": f"{day_of_week} {result_date.day} de {months_spanish[result_date.month - 1]}",
        "confidence": confidence
    }


# =============================================================================
# HERRAMIENTA 3: validate_payment_date
# =============================================================================

def validate_payment_date(
    proposed_date: str,
    current_date: Optional[str] = None
) -> dict:
    """
    Verifica si una fecha de pago propuesta está dentro del rango permitido.
    
    El rango válido es desde la fecha actual hasta el último día del mes
    en curso. Esta validación es crucial para cumplir con el requisito
    de obtener compromisos antes de fin de mes.
    
    Args:
        proposed_date: Fecha propuesta en formato ISO YYYY-MM-DD.
        current_date: Fecha actual para cálculos (default: hoy).
            Útil para testing y simulaciones.
    
    Returns:
        dict: Resultado de validación con estructura:
            - is_valid (bool): Si la fecha está en rango
            - proposed_date (str): Fecha propuesta
            - deadline (str): Último día válido (fin de mes)
            - days_until_deadline (int): Días hasta fin de mes
            - days_from_now (int): Días desde hoy
            - suggested_alternatives (list): Fechas alternativas si inválida
    
    Example:
        >>> result = validate_payment_date("2026-02-25", "2026-02-09")
        >>> result["is_valid"]
        True
    """
    if current_date:
        today = datetime.strptime(current_date, "%Y-%m-%d")
    else:
        today = datetime.now()
    
    proposed = datetime.strptime(proposed_date, "%Y-%m-%d")
    
    # Calcular fin de mes
    last_day_of_month = calendar.monthrange(today.year, today.month)[1]
    deadline = today.replace(day=last_day_of_month)
    
    # Validaciones
    is_past = proposed < today
    is_after_deadline = proposed > deadline
    is_valid = not is_past and not is_after_deadline
    
    days_from_now = (proposed - today).days
    days_until_deadline = (deadline - today).days
    
    if is_valid:
        return {
            "is_valid": True,
            "proposed_date": proposed_date,
            "deadline": deadline.strftime("%Y-%m-%d"),
            "days_until_deadline": (deadline - proposed).days,
            "days_from_now": days_from_now
        }
    else:
        # Generar alternativas sugeridas
        alternatives = []
        if is_after_deadline:
            # Sugerir últimos días del mes
            for offset in [3, 0]:  # 3 días antes, y el último día
                alt_date = deadline - timedelta(days=offset)
                if alt_date >= today:
                    alternatives.append(alt_date.strftime("%Y-%m-%d"))
        
        return {
            "is_valid": False,
            "proposed_date": proposed_date,
            "deadline": deadline.strftime("%Y-%m-%d"),
            "days_past_deadline": (proposed - deadline).days if is_after_deadline else None,
            "is_past_date": is_past,
            "suggested_alternatives": alternatives,
            "message": "La fecha propuesta excede el fin de mes. Por favor, elija una fecha anterior."
        }


# =============================================================================
# HERRAMIENTA 4: register_payment_commitment
# =============================================================================

def register_payment_commitment(
    account_id: str,
    commitment_date: str,
    commitment_amount: float,
    payment_method: Optional[str] = None,
    notes: Optional[str] = None
) -> dict:
    """
    Registra un compromiso de pago aceptado en el sistema.
    
    Esta herramienta persiste el acuerdo alcanzado con el deudor,
    programa recordatorios automáticos y actualiza el estado de
    la cuenta.
    
    Args:
        account_id: Identificador único de la cuenta.
        commitment_date: Fecha del compromiso en formato YYYY-MM-DD.
        commitment_amount: Monto que el deudor se compromete a pagar.
        payment_method: Método de pago acordado (opcional).
            Valores: "transferencia", "efectivo", "tarjeta", "débito_automático"
        notes: Notas adicionales sobre el acuerdo (opcional).
    
    Returns:
        dict: Confirmación del registro con estructura:
            - success (bool): Si se registró correctamente
            - commitment_id (str): ID único del compromiso
            - summary (dict): Resumen del compromiso
            - reminder_scheduled (bool): Si se programó recordatorio
    
    Raises:
        InvalidAccountError: Si la cuenta no es válida
        DatePastDeadlineError: Si la fecha está fuera de rango
        DuplicateCommitmentError: Si ya existe un compromiso activo
    
    Example:
        >>> result = register_payment_commitment(
        ...     account_id="ACC-12345",
        ...     commitment_date="2026-02-25",
        ...     commitment_amount=15000.00,
        ...     payment_method="transferencia"
        ... )
        >>> result["success"]
        True
    """
    # STUB: En producción, persistir en base de datos
    
    # Generar ID único para el compromiso
    commitment_id = f"COM-{datetime.now().strftime('%Y-%m-%d')}-{hash(account_id) % 1000:03d}"
    
    return {
        "success": True,
        "commitment_id": commitment_id,
        "summary": {
            "date": commitment_date,
            "amount": commitment_amount,
            "account_id": account_id,
            "payment_method": payment_method or "no especificado"
        },
        "reminder_scheduled": True,
        "reminder_date": (datetime.strptime(commitment_date, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d"),
        "notes": notes
    }


# =============================================================================
# HERRAMIENTA 5: end_call
# =============================================================================

def end_call(
    account_id: str,
    reason: str,
    outcome: CallOutcome,
    notes: Optional[str] = None,
    schedule_callback: bool = False,
    callback_datetime: Optional[str] = None
) -> dict:
    """
    Finaliza la llamada telefónica y registra el resultado.
    
    Esta herramienta cierra la sesión de llamada, registra el resultado
    para métricas y, opcionalmente, programa una llamada de seguimiento.
    
    Args:
        account_id: Identificador único de la cuenta.
        reason: Motivo de finalización de la llamada.
            Valores: "commitment_obtained", "no_answer", "wrong_person",
                     "refused", "requested_no_contact", "technical_issue",
                     "transferred"
        outcome: Resultado de la llamada (CallOutcome enum).
        notes: Notas adicionales sobre la llamada (opcional).
        schedule_callback: Si se debe programar una rellamada (default: False).
        callback_datetime: Fecha/hora para la rellamada en formato ISO.
    
    Returns:
        dict: Resumen de cierre con estructura:
            - call_ended (bool): Confirmación de cierre
            - call_id (str): ID único de la llamada
            - duration_seconds (int): Duración de la llamada
            - outcome (str): Resultado final
            - callback_scheduled (bool): Si se programó rellamada
    
    Example:
        >>> result = end_call(
        ...     account_id="ACC-12345",
        ...     reason="commitment_obtained",
        ...     outcome=CallOutcome.SUCCESS,
        ...     notes="Cliente cooperativo, pago programado para el 25"
        ... )
        >>> result["call_ended"]
        True
    """
    # STUB: En producción, integrar con sistema telefónico y CRM
    
    call_id = f"CALL-{datetime.now().strftime('%Y-%m-%d')}-{hash(account_id) % 1000:03d}"
    
    response = {
        "call_ended": True,
        "call_id": call_id,
        "duration_seconds": 245,  # Se obtendría del sistema telefónico
        "outcome": outcome.value if isinstance(outcome, CallOutcome) else outcome,
        "reason": reason,
        "callback_scheduled": schedule_callback
    }
    
    if schedule_callback and callback_datetime:
        response["callback_datetime"] = callback_datetime
    
    if notes:
        response["notes"] = notes
    
    return response


# =============================================================================
# HERRAMIENTA 6: transfer_to_agent
# =============================================================================

def transfer_to_agent(
    account_id: str,
    reason: TransferReason,
    context_summary: str,
    priority: Priority = Priority.MEDIUM
) -> dict:
    """
    Transfiere la llamada a un agente humano.
    
    Esta herramienta inicia el proceso de transferencia, coloca al
    cliente en cola y proporciona al agente humano un resumen del
    contexto de la conversación para continuidad.
    
    Args:
        account_id: Identificador único de la cuenta.
        reason: Motivo de la transferencia (TransferReason enum).
        context_summary: Resumen de la conversación para el agente.
            Debe incluir: qué se intentó, por qué no funcionó,
            estado emocional del cliente si es relevante.
        priority: Nivel de prioridad (default: MEDIUM).
            Valores: LOW, MEDIUM, HIGH
    
    Returns:
        dict: Estado de la transferencia con estructura:
            - transfer_initiated (bool): Si se inició la transferencia
            - queue_position (int): Posición en cola
            - estimated_wait_seconds (int): Tiempo estimado de espera
            - agent_briefed (bool): Si el agente recibió el contexto
            - handoff_message (str): Mensaje para decir al cliente
    
    Example:
        >>> result = transfer_to_agent(
        ...     account_id="ACC-12345",
        ...     reason=TransferReason.NEGOTIATION_STALLED,
        ...     context_summary="Cliente no acepta fechas dentro del mes. "
        ...                     "Propuso marzo pero se le explicó la política. "
        ...                     "Actitud colaborativa pero firme.",
        ...     priority=Priority.MEDIUM
        ... )
        >>> result["transfer_initiated"]
        True
    """
    # STUB: En producción, integrar con sistema de cola y ACD
    
    # Prioridad afecta posición en cola (simulación)
    queue_positions = {
        Priority.HIGH: 1,
        Priority.MEDIUM: 3,
        Priority.LOW: 5
    }
    
    estimated_waits = {
        Priority.HIGH: 15,
        Priority.MEDIUM: 45,
        Priority.LOW: 90
    }
    
    return {
        "transfer_initiated": True,
        "queue_position": queue_positions.get(priority, 3),
        "estimated_wait_seconds": estimated_waits.get(priority, 45),
        "agent_briefed": True,
        "context_summary": context_summary,
        "handoff_message": "Un momento por favor, lo estoy comunicando con un especialista que podrá asistirle mejor.",
        "reason": reason.value if isinstance(reason, TransferReason) else reason
    }


# =============================================================================
# SCHEMAS PARA FUNCTION CALLING (OpenAI/Anthropic Format)
# =============================================================================

TOOL_SCHEMAS = [
    {
        "name": "validate_identity",
        "description": "Verifica que la persona en línea es el titular de la deuda. Usar ANTES de revelar información sensible.",
        "parameters": {
            "type": "object",
            "properties": {
                "account_id": {
                    "type": "string",
                    "description": "ID de la cuenta del deudor"
                },
                "verification_data": {
                    "type": "object",
                    "properties": {
                        "last_dni_digits": {"type": "string", "description": "Últimos 4 dígitos del DNI"},
                        "birth_date": {"type": "string", "description": "Fecha de nacimiento YYYY-MM-DD"},
                        "full_name": {"type": "string", "description": "Nombre completo declarado"}
                    }
                }
            },
            "required": ["account_id", "verification_data"]
        }
    },
    {
        "name": "normalize_date",
        "description": "Convierte expresiones de fecha en lenguaje natural (mañana, el viernes, fin de mes) a fechas ISO 8601.",
        "parameters": {
            "type": "object",
            "properties": {
                "date_expression": {
                    "type": "string",
                    "description": "Expresión de fecha en lenguaje natural"
                },
                "reference_date": {
                    "type": "string",
                    "description": "Fecha de referencia YYYY-MM-DD (opcional, default: hoy)"
                }
            },
            "required": ["date_expression"]
        }
    },
    {
        "name": "validate_payment_date",
        "description": "Verifica si una fecha de pago está dentro del rango válido (antes de fin de mes).",
        "parameters": {
            "type": "object",
            "properties": {
                "proposed_date": {
                    "type": "string",
                    "description": "Fecha propuesta en formato YYYY-MM-DD"
                },
                "current_date": {
                    "type": "string",
                    "description": "Fecha actual (opcional, default: hoy)"
                }
            },
            "required": ["proposed_date"]
        }
    },
    {
        "name": "register_payment_commitment",
        "description": "Registra un compromiso de pago aceptado. Usar solo después de confirmar verbalmente con el deudor.",
        "parameters": {
            "type": "object",
            "properties": {
                "account_id": {"type": "string", "description": "ID de la cuenta"},
                "commitment_date": {"type": "string", "description": "Fecha del compromiso YYYY-MM-DD"},
                "commitment_amount": {"type": "number", "description": "Monto comprometido"},
                "payment_method": {"type": "string", "description": "Método de pago acordado"},
                "notes": {"type": "string", "description": "Notas adicionales"}
            },
            "required": ["account_id", "commitment_date", "commitment_amount"]
        }
    },
    {
        "name": "end_call",
        "description": "Finaliza la llamada telefónica y registra el resultado.",
        "parameters": {
            "type": "object",
            "properties": {
                "account_id": {"type": "string", "description": "ID de la cuenta"},
                "reason": {
                    "type": "string",
                    "enum": ["commitment_obtained", "no_answer", "wrong_person", "refused", "requested_no_contact", "technical_issue", "transferred"],
                    "description": "Motivo de finalización"
                },
                "outcome": {
                    "type": "string",
                    "enum": ["success", "no_commitment", "wrong_person", "no_response", "requested_no_contact"],
                    "description": "Resultado de la llamada"
                },
                "notes": {"type": "string", "description": "Notas adicionales"},
                "schedule_callback": {"type": "boolean", "description": "Programar rellamada"},
                "callback_datetime": {"type": "string", "description": "Fecha/hora para rellamada"}
            },
            "required": ["account_id", "reason", "outcome"]
        }
    },
    {
        "name": "transfer_to_agent",
        "description": "Transfiere la llamada a un agente humano. Usar en situaciones complejas o cuando se alcanza el límite de intentos.",
        "parameters": {
            "type": "object",
            "properties": {
                "account_id": {"type": "string", "description": "ID de la cuenta"},
                "reason": {
                    "type": "string",
                    "enum": ["verification_failed", "negotiation_stalled", "customer_request", "hostile_behavior", "complex_situation", "payment_arrangement"],
                    "description": "Motivo de la transferencia"
                },
                "context_summary": {
                    "type": "string",
                    "description": "Resumen de la conversación para el agente humano"
                },
                "priority": {
                    "type": "string",
                    "enum": ["low", "medium", "high"],
                    "description": "Prioridad de la transferencia"
                }
            },
            "required": ["account_id", "reason", "context_summary"]
        }
    }
]


# =============================================================================
# EJEMPLO DE USO
# =============================================================================

if __name__ == "__main__":
    # Ejemplo de flujo completo
    
    # 1. Verificar identidad
    identity_result = validate_identity(
        account_id="ACC-12345",
        verification_data=VerificationData(last_dni_digits="4567")
    )
    print("1. Verificación:", identity_result)
    
    # 2. Normalizar fecha ambigua
    date_result = normalize_date("el viernes")
    print("2. Fecha normalizada:", date_result)
    
    # 3. Validar fecha de pago
    if "normalized_date" in date_result:
        validation_result = validate_payment_date(date_result["normalized_date"])
        print("3. Validación fecha:", validation_result)
    
    # 4. Registrar compromiso
    commitment_result = register_payment_commitment(
        account_id="ACC-12345",
        commitment_date="2026-02-25",
        commitment_amount=15000.00
    )
    print("4. Compromiso:", commitment_result)
    
    # 5. Finalizar llamada
    end_result = end_call(
        account_id="ACC-12345",
        reason="commitment_obtained",
        outcome=CallOutcome.SUCCESS
    )
    print("5. Llamada finalizada:", end_result)
