"""
error_handler.py
Manejador central de errores y advertencias del compilador.
"""
from typing import Any, List, Optional

from Token import Token
from error_types import (CompilerError, ErrorCode, NivelError,
                         ERRORES_LEXICOS)


class FatalCompilerError(Exception):
    """Se lanza al registrar un error de nivel FATAL (aborta el analisis)."""


class ErrorHandler:
    def __init__(self):
        self.errors: List[CompilerError] = []
        self.warnings: List[CompilerError] = []
        self.has_errors: bool = False
        self.has_warnings: bool = False

    # ------------------------------------------------------------------
    # Almacenamiento
    # ------------------------------------------------------------------
    def add_error(self, error: CompilerError) -> None:
        self.errors.append(error)
        self.has_errors = True
        if error.error_code.nivel == NivelError.FATAL:
            raise FatalCompilerError(str(error))

    def add_warning(self, warning: CompilerError) -> None:
        self.warnings.append(warning)
        self.has_warnings = True

    # ------------------------------------------------------------------
    # Metodo principal de reporte
    # ------------------------------------------------------------------
    def report(self, error_code: ErrorCode, mensaje: str, linea: int,
               columna: int, posicion: int = 0,
               token: Optional[Token] = None,
               contexto: Any = None) -> CompilerError:
        """Registra un error o advertencia segun el nivel de su codigo."""
        error = CompilerError(
            error_code=error_code,
            mensaje=mensaje,
            linea=linea,
            columna=columna,
            posicion=posicion,
            token=token,
            contexto=contexto,
        )
        if error_code.nivel == NivelError.WARNING:
            self.add_warning(error)
        else:
            self.add_error(error)
        return error

    # ------------------------------------------------------------------
    # Metodos utilitarios para el escaner
    # ------------------------------------------------------------------
    def report_unknown_char(self, char: str, linea: int, columna: int,
                            posicion: int = 0) -> CompilerError:
        return self.report(ERRORES_LEXICOS["UNKNOWN_CHAR"],
                           f"Carácter no reconocido: '{char}'",
                           linea, columna, posicion)

    def report_unterminated_string(self, linea: int, columna: int,
                                   posicion: int = 0) -> CompilerError:
        return self.report(ERRORES_LEXICOS["UNTERMINATED_STRING"],
                           "Cadena de texto sin cerrar (falta comilla de cierre)",
                           linea, columna, posicion)

    def report_invalid_number(self, texto: str, linea: int, columna: int,
                              posicion: int = 0) -> CompilerError:
        return self.report(ERRORES_LEXICOS["INVALID_NUMBER"],
                           f"Formato numérico inválido: '{texto}'",
                           linea, columna, posicion)

    def report_invalid_escape(self, secuencia: str, linea: int, columna: int,
                              posicion: int = 0) -> CompilerError:
        return self.report(ERRORES_LEXICOS["INVALID_ESCAPE"],
                           f"Secuencia de escape inválida: '{secuencia}'",
                           linea, columna, posicion)

    def report_leading_zeros(self, texto: str, linea: int, columna: int,
                             posicion: int = 0) -> CompilerError:
        return self.report(ERRORES_LEXICOS["LEADING_ZEROS"],
                           f"Número con ceros a la izquierda: '{texto}'",
                           linea, columna, posicion)

    # ------------------------------------------------------------------
    # Consultas y limpieza
    # ------------------------------------------------------------------
    def clear(self) -> None:
        """Limpia errores, advertencias y banderas de estado."""
        self.errors.clear()
        self.warnings.clear()
        self.has_errors = False
        self.has_warnings = False

    def get_error_count(self) -> int:
        return len(self.errors)

    def get_warning_count(self) -> int:
        return len(self.warnings)
