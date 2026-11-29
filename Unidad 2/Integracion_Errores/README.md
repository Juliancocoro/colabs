# U2 A3 - Integracion del Modulo de Gestion de Errores en un Scanner

Programacion de Sistemas de Base I - Unidad 2
Alumno: Carlos Julian Rocha Coronado

## Archivos
- `error_types.py`: `NivelError`, `FaseError`, `ErrorCode`, `CompilerError` y catalogos de errores (lexicos, sintacticos y semanticos).
- `error_handler.py`: `ErrorHandler` (almacena errores/advertencias, banderas, errores fatales y metodos `report_*`).
- `error_reporter.py`: `ErrorReporter` (linea de codigo con puntero `^`, preserva tabuladores).
- `Scanner.py`: escaner que reporta al `error_handler` en lugar de lanzar excepciones.
- `Token.py` y `TokenTypes.py`: clase Token y catalogo de tokens.
- `main.py`: punto de entrada que integra todo el flujo.

## Ejecucion
```
python main.py
```
