"""
main.py
Punto de entrada: integra Scanner + ErrorHandler + ErrorReporter.

Flujo (por cada programa analizado):
  1. Instanciar el manejador de errores
  2. Inyectarlo al instanciar el Scanner
  3. Escanear
  4. Mostrar los tokens reconocidos
  5. Imprimir errores/advertencias con contexto y puntero '^'
  6. Validar el estado final y detener la ejecucion si hay errores
"""
import sys

from Scanner import Scanner
from error_handler import ErrorHandler, FatalCompilerError
from error_reporter import ErrorReporter
from error_types import ERRORES_SEMANTICOS, ERRORES_LEXICOS

PROGRAMA_VALIDO = '''\
avanzar 100
girar 90
si verdadero entonces
    rotulo "Hola Mundo"
fin_si
'''

PROGRAMA_CON_ERRORES = (
    'avanzar 100 @\n'
    'girar 12abc\n'
    '\tsi verdadero entonces ?\n'
    '    rotulo "Hola sin cerrar\n'
    'rotulo "Tab\\q y escape"\n'
    'avanzar 007\n'
    'fin_si\n'
)


def analizar(codigo: str, nombre: str) -> bool:
    """Analiza un programa. Devuelve True si no hubo errores."""
    print("=" * 62)
    print(f" ANÁLISIS LÉXICO: {nombre}")
    print("=" * 62)

    # 1. Instanciar el manejador de errores
    error_handler = ErrorHandler()
    # 2. Instanciar el scanner inyectando el error_handler
    scanner = Scanner(codigo, error_handler)
    # 3. Escanear tokens
    tokens = scanner.scan_tokens()

    # 4. Mostrar tokens reconocidos
    print("\n--- Tokens generados ---")
    for token in tokens:
        if not token.is_newline():
            print(token)

    # 5. Imprimir errores y advertencias con contexto
    ErrorReporter.print_errors(error_handler.errors,
                               error_handler.warnings,
                               source_code=codigo)

    # 6. Resumen de estado y detencion si hay errores
    if error_handler.has_errors:
        print("\n⚠ El análisis léxico encontró errores. "
              "La ejecución posterior se ha detenido.")
        return False

    print("\n✔ Análisis léxico completado sin errores.")
    return True


def demo_error_fatal() -> None:
    """Demuestra el mecanismo de errores fatales del ErrorHandler."""
    print("=" * 62)
    print(" PRUEBA DE ERROR FATAL")
    print("=" * 62)
    handler = ErrorHandler()
    try:
        handler.report(ERRORES_SEMANTICOS["DIVISION_BY_ZERO"],
                       "División entre cero detectada", 4, 9, 30)
    except FatalCompilerError as e:
        print("Se interrumpió el análisis por un error fatal:")
        print(" ", e)
    print(f"Errores registrados antes de abortar: {handler.get_error_count()}"
          f" | has_errors = {handler.has_errors}")


def verificaciones() -> int:
    """Pruebas automaticas del modulo de errores."""
    fallos = 0

    def check(desc, cond):
        nonlocal fallos
        print(f"  [{'OK  ' if cond else 'FALLO'}] {desc}")
        if not cond:
            fallos += 1

    print("=" * 62)
    print(" VERIFICACIONES AUTOMÁTICAS")
    print("=" * 62)

    # Programa valido: sin errores ni advertencias
    h = ErrorHandler()
    Scanner(PROGRAMA_VALIDO, h).scan_tokens()
    check("Programa válido: sin errores ni advertencias",
          not h.has_errors and not h.has_warnings)

    # Programa con errores: codigos esperados
    h = ErrorHandler()
    Scanner(PROGRAMA_CON_ERRORES, h).scan_tokens()
    codigos = [e.error_code.codigo for e in h.errors]
    check("Detecta caracteres desconocidos (L001) x2 ('@' y '?')",
          codigos.count("L001") == 2)
    check("Detecta número inválido (L003) en '12abc'", "L003" in codigos)
    check("Detecta cadena sin terminar (L002)", "L002" in codigos)
    check("Detecta escape inválido (L004) en '\\q'", "L004" in codigos)
    check("Ceros a la izquierda es ADVERTENCIA (L005), no error",
          [w.error_code.codigo for w in h.warnings] == ["L005"]
          and "L005" not in codigos)
    check("Banderas has_errors / has_warnings activas",
          h.has_errors and h.has_warnings)

    # Posiciones exactas
    primero = h.errors[0]
    check("Primer error en línea 1, columna 13 ('@')",
          (primero.linea, primero.columna) == (1, 13))

    # Puntero con tabulador preservado
    err_tab = [e for e in h.errors if e.linea == 3][0]
    texto = ErrorReporter.format_error_with_context(err_tab,
                                                    PROGRAMA_CON_ERRORES)
    lineas = texto.split('\n')
    check("Tabulador preservado: la línea de código y la del puntero "
          "comparten la misma indentación",
          lineas[1].startswith("    \t") and lineas[2].startswith("    \t"))
    check("El puntero '^' cae justo bajo el carácter '?'",
          lineas[1].index('?') == lineas[2].index('^'))

    # clear()
    h.clear()
    check("clear() limpia errores, advertencias y banderas",
          h.get_error_count() == 0 and h.get_warning_count() == 0
          and not h.has_errors and not h.has_warnings)

    # Fatal
    h = ErrorHandler()
    lanzo = False
    try:
        h.report(ERRORES_SEMANTICOS["DIVISION_BY_ZERO"], "x", 1, 1)
    except FatalCompilerError:
        lanzo = True
    check("Un error FATAL lanza FatalCompilerError y queda registrado",
          lanzo and h.get_error_count() == 1)

    # Scanner por defecto sin handler inyectado
    s = Scanner("@")
    s.scan_tokens()
    check("Scanner crea su propio ErrorHandler si no se inyecta uno",
          s.error_handler.has_errors)

    # Scanner no lanza excepciones directas
    try:
        Scanner('@ #  "abc').scan_tokens()
        sin_excepcion = True
    except Exception:
        sin_excepcion = False
    check("El Scanner no lanza excepciones ante errores léxicos",
          sin_excepcion)

    return fallos


def main() -> int:
    ok_valido = analizar(PROGRAMA_VALIDO, "programa válido")
    print()
    ok_errores = analizar(PROGRAMA_CON_ERRORES, "programa con errores")
    print()
    demo_error_fatal()
    print()
    fallos = verificaciones()
    print("\n" + "=" * 62)
    print(" RESULTADO:", "todas las verificaciones pasaron."
          if fallos == 0 else f"{fallos} verificación(es) fallaron.")
    print("=" * 62)
    # Codigo de salida: 0 si el modulo de errores se comporta como se espera
    return 0 if (ok_valido and not ok_errores and fallos == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
