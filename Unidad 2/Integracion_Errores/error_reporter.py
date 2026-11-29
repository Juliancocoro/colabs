"""
error_reporter.py
Formateo visual de errores: linea exacta del codigo fuente y puntero '^'
en la columna donde se detecto el fallo.
"""
from typing import List, Optional

from error_types import CompilerError


class ErrorReporter:

    @staticmethod
    def format_error_with_context(error: CompilerError,
                                  source_code: str) -> str:
        """
        Devuelve el error con la linea de codigo fuente y un puntero '^'.
        Preserva los tabuladores (el puntero usa '\\t' donde el codigo
        tiene '\\t') y limpia los retornos de carro ('\\r').
        """
        lineas = source_code.replace('\r', '').split('\n')
        if 1 <= error.linea <= len(lineas):
            linea_ctx = lineas[error.linea - 1]
            prefijo = linea_ctx[:max(0, error.columna - 1)]
            relleno = ''.join('\t' if ch == '\t' else ' ' for ch in prefijo)
            return (f"{error}\n"
                    f"    {linea_ctx}\n"
                    f"    {relleno}^")
        return str(error)

    @staticmethod
    def print_errors(errors: List[CompilerError],
                     warnings: List[CompilerError],
                     source_code: Optional[str] = None,
                     show_warnings: bool = True) -> None:
        """Imprime todos los errores y advertencias registrados."""
        if errors:
            print("\n=== ERRORES ===")
            for error in errors:
                if source_code:
                    print(ErrorReporter.format_error_with_context(
                        error, source_code))
                else:
                    print(f"✗ {error}")

        if warnings and show_warnings:
            print("\n=== ADVERTENCIAS ===")
            for warning in warnings:
                if source_code:
                    print(ErrorReporter.format_error_with_context(
                        warning, source_code))
                else:
                    print(f"⚠ {warning}")

        print(f"\nResumen: {len(errors)} error(es), "
              f"{len(warnings)} advertencia(s).")

    @staticmethod
    def generate_error_report(errors: List[CompilerError],
                              warnings: List[CompilerError]) -> str:
        """Genera un reporte consolidado en formato texto."""
        reporte = []
        if errors:
            reporte.append("=== ERRORES ===")
            for error in errors:
                reporte.append(f"[ERROR] {error}")
        if warnings:
            reporte.append("\n=== ADVERTENCIAS ===")
            for warning in warnings:
                reporte.append(f"[WARNING] {warning}")
        reporte.append(f"\nTotal: {len(errors)} error(es), "
                       f"{len(warnings)} advertencia(s).")
        return "\n".join(reporte)
