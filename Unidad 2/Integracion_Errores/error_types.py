"""
error_types.py
Catalogo y estructuras del modulo de gestion de errores:
niveles, fases de compilacion, codigos de error y la estructura CompilerError.
"""
from dataclasses import dataclass
from enum import Enum, auto
from typing import Any, Optional

from Token import Token


class NivelError(Enum):
    WARNING = auto()   # advertencia: no impide continuar
    ERROR = auto()     # error: el programa no es valido
    FATAL = auto()     # error fatal: se aborta de inmediato


class FaseError(Enum):
    LEXICO = "Léxico"
    SINTAXIS = "Sintáctico"
    SEMANTICO = "Semántico"
    RUNTIME = "Ejecución"


@dataclass(frozen=True)
class ErrorCode:
    codigo: str
    descripcion: str
    nivel: NivelError
    fase: FaseError


# ----------------------------------------------------------------------
# Catalogo de errores lexicos
# ----------------------------------------------------------------------
ERRORES_LEXICOS = {
    "UNKNOWN_CHAR": ErrorCode("L001", "Carácter desconocido",
                              NivelError.ERROR, FaseError.LEXICO),
    "UNTERMINATED_STRING": ErrorCode("L002", "Cadena sin terminar",
                                     NivelError.ERROR, FaseError.LEXICO),
    "INVALID_NUMBER": ErrorCode("L003", "Número inválido",
                                NivelError.ERROR, FaseError.LEXICO),
    "INVALID_ESCAPE": ErrorCode("L004", "Secuencia de escape inválida",
                                NivelError.ERROR, FaseError.LEXICO),
    "LEADING_ZEROS": ErrorCode("L005", "Número con ceros a la izquierda",
                               NivelError.WARNING, FaseError.LEXICO),
}

# ----------------------------------------------------------------------
# Catalogo de errores sintacticos (preparado para la siguiente fase)
# ----------------------------------------------------------------------
ERRORES_SINTAXIS = {
    "UNEXPECTED_TOKEN": ErrorCode("S001", "Token inesperado",
                                  NivelError.ERROR, FaseError.SINTAXIS),
    "MISSING_TOKEN": ErrorCode("S002", "Token esperado no encontrado",
                               NivelError.ERROR, FaseError.SINTAXIS),
    "INCOMPLETE_EXPRESSION": ErrorCode("S003", "Expresión incompleta",
                                       NivelError.ERROR, FaseError.SINTAXIS),
}

# ----------------------------------------------------------------------
# Catalogo de errores semanticos
# ----------------------------------------------------------------------
ERRORES_SEMANTICOS = {
    "UNDEFINED_VARIABLE": ErrorCode("E001", "Variable no definida",
                                    NivelError.ERROR, FaseError.SEMANTICO),
    "TYPE_MISMATCH": ErrorCode("E002", "Incompatibilidad de tipos",
                               NivelError.ERROR, FaseError.SEMANTICO),
    "DIVISION_BY_ZERO": ErrorCode("E003", "División por cero",
                                  NivelError.FATAL, FaseError.SEMANTICO),
    "USE_BEFORE_INIT": ErrorCode("E004", "Variable usada sin inicializar",
                                 NivelError.ERROR, FaseError.SEMANTICO),
}


@dataclass
class CompilerError:
    error_code: ErrorCode
    mensaje: str
    linea: int
    columna: int
    posicion: int = 0
    token: Optional[Token] = None
    contexto: Optional[Any] = None

    def __str__(self) -> str:
        etiqueta = {NivelError.WARNING: "Advertencia",
                    NivelError.ERROR: "Error",
                    NivelError.FATAL: "Fatal"}[self.error_code.nivel]
        return (f"[{self.error_code.fase.value}][{etiqueta} "
                f"{self.error_code.codigo}]: {self.mensaje} "
                f"(Línea {self.linea}, Columna {self.columna})")
