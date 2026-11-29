"""
main.py
Punto de entrada y pruebas de la practica:
U2 A2 - Extension de Validadores Lexicos en Token.
"""
from Scanner import Scanner
from Token import Token
from TokenTypes import TokenType

CODIGO_PRUEBA = '''\
// Programa de prueba con todos los elementos del lenguaje
total = (10 + 5) * 2 - 8 / 4 % 3
mientras total >= 5 y total != 100 o !falso entonces
    avanzar total
    si total == 20 entonces
        girar 90
    sino
        color_lapiz rojo
    fin_si
    total = total - 1
fin_mientras
para i = 0 : 10
    rotulo "Hola mundo"
fin_para
repetir
    lista[0] = 1.5, 2
    avanzar 10.
fin_repetir
si total < 3 y total > 1 o total <= 2 entonces
    escribir "ok"
fin_si
{ x }
'''

CODIGO_CON_ERRORES = 'avanzar 100 @ girar 90 # rotulo "sin cerrar'


def mostrar_tokens(tokens):
    print(f"{'LINEA':<6} {'COL':<5} {'TIPO':<16} VALOR")
    print("-" * 50)
    for t in tokens:
        if t.is_newline():
            continue
        print(f"{t.linea:<6} {t.columna:<5} {t.type.name:<16} {t.value!r}")


# ----------------------------------------------------------------------
# Pruebas unitarias de los validadores (cada uno de forma independiente)
# ----------------------------------------------------------------------
def probar_validadores():
    fallos = 0

    def check(descripcion, condicion):
        nonlocal fallos
        estado = "OK  " if condicion else "FALLO"
        if not condicion:
            fallos += 1
        print(f"  [{estado}] {descripcion}")

    def tok(tipo, valor=""):
        return Token(tipo, valor, 1)

    print("\n--- Operadores aritmeticos ---")
    for simbolo, tipo in [('+', TokenType.SUMA), ('-', TokenType.RESTA),
                          ('*', TokenType.MULTIPLICACION),
                          ('/', TokenType.DIVISION), ('%', TokenType.MODULO)]:
        t = Scanner(simbolo).scan_tokens()[0]
        check(f"'{simbolo}' -> {tipo.name} y is_arithmetic_operator()",
              t.type == tipo and t.is_arithmetic_operator()
              and not t.is_comparison_operator()
              and not t.is_logical_operator())

    print("\n--- Operadores de comparacion ---")
    for simbolo, tipo in [('==', TokenType.IGUAL), ('!=', TokenType.DIFERENTE),
                          ('<', TokenType.MENOR), ('>', TokenType.MAYOR),
                          ('<=', TokenType.MENOR_IGUAL),
                          ('>=', TokenType.MAYOR_IGUAL)]:
        tokens = Scanner(simbolo).scan_tokens()
        t = tokens[0]
        check(f"'{simbolo}' -> {tipo.name} (1 solo token) y is_comparison_operator()",
              t.type == tipo and t.is_comparison_operator()
              and len(tokens) == 2)   # operador + EOF

    print("\n--- Operadores logicos ---")
    for simbolo, tipo in [('y', TokenType.AND), ('o', TokenType.OR),
                          ('!', TokenType.NOT)]:
        t = Scanner(simbolo).scan_tokens()[0]
        check(f"'{simbolo}' -> {tipo.name} y is_logical_operator()",
              t.type == tipo and t.is_logical_operator()
              and not t.is_arithmetic_operator())

    print("\n--- Asignacion vs igualdad ---")
    t = Scanner('=').scan_tokens()[0]
    check("'=' -> ASIGNACION (is_assignment_operator, is_operator)",
          t.type == TokenType.ASIGNACION and t.is_assignment_operator()
          and t.is_operator() and not t.is_comparison_operator())

    print("\n--- Delimitadores ---")
    for simbolo, tipo in [(',', TokenType.COMA), ('.', TokenType.PUNTO),
                          (';', TokenType.PUNTO_COMA),
                          (':', TokenType.DOS_PUNTOS)]:
        t = Scanner(simbolo).scan_tokens()[0]
        check(f"'{simbolo}' -> {tipo.name} y is_delimiter()",
              t.type == tipo and t.is_delimiter() and not t.is_grouping())

    print("\n--- Simbolos de agrupacion ---")
    for simbolo, tipo in [('(', TokenType.PAREN_IZQ), (')', TokenType.PAREN_DER),
                          ('{', TokenType.LLAVE_IZQ), ('}', TokenType.LLAVE_DER),
                          ('[', TokenType.CORCHETE_IZQ),
                          (']', TokenType.CORCHETE_DER)]:
        t = Scanner(simbolo).scan_tokens()[0]
        check(f"'{simbolo}' -> {tipo.name} y is_grouping()",
              t.type == tipo and t.is_grouping() and not t.is_delimiter())
    check("'(' es is_opening_symbol y ')' es is_closing_symbol",
          Scanner('(').scan_tokens()[0].is_opening_symbol()
          and Scanner(')').scan_tokens()[0].is_closing_symbol())

    print("\n--- Palabras clave de cierre ---")
    cierres = [
        ('fin_si', TokenType.FIN_SI, 'is_fin_si'),
        ('fin_mientras', TokenType.FIN_MIENTRAS, 'is_fin_mientras'),
        ('fin_para', TokenType.FIN_PARA, 'is_fin_para'),
        ('fin_repetir', TokenType.FIN_REPETIR, 'is_fin_repetir'),
    ]
    for palabra, tipo, metodo in cierres:
        t = Scanner(palabra).scan_tokens()[0]
        check(f"'{palabra}' -> {tipo.name}, {metodo}() e is_closing_keyword()",
              t.type == tipo and getattr(t, metodo)()
              and t.is_closing_keyword() and t.is_keyword())
        # los demas validadores de cierre deben dar False
        otros = [m for _, _, m in cierres if m != metodo]
        check(f"'{palabra}' no activa los otros validadores de cierre",
              not any(getattr(t, m)() for m in otros))

    print("\n--- Registro en el diccionario del Scanner ---")
    esc = Scanner("")
    for palabra, tipo, _ in cierres:
        check(f"keywords['{palabra}'] == {tipo.name}",
              esc.keywords.get(palabra) == tipo)

    print("\n--- Casos limite ---")
    t = Scanner('fin').scan_tokens()[0]
    check("'fin' (sin guion bajo) es un ID, no un cierre",
          t.type == TokenType.ID and not t.is_closing_keyword())
    t = Scanner('yo').scan_tokens()[0]
    check("'yo' es un ID (no se confunde con 'y' ni 'o')",
          t.type == TokenType.ID)
    t = Scanner('3.14').scan_tokens()[0]
    check("'3.14' es NUMERO con valor float 3.14",
          t.is_numeric() and t.value == 3.14)
    toks = Scanner('a >= b').scan_tokens()
    check("'a >= b' -> ID, MAYOR_IGUAL, ID, EOF",
          [x.type for x in toks] == [TokenType.ID, TokenType.MAYOR_IGUAL,
                                     TokenType.ID, TokenType.EOF])

    return fallos


def main():
    print("=" * 60)
    print(" ANALISIS LEXICO - PRUEBA COMPLETA")
    print("=" * 60)
    escaner = Scanner(CODIGO_PRUEBA)
    tokens = escaner.scan_tokens()
    mostrar_tokens(tokens)
    print(f"\nTotal de tokens: {len(tokens)} | Errores lexicos: {len(escaner.errores)}")

    print("\n" + "=" * 60)
    print(" CLASIFICACION CON LOS VALIDADORES DE Token")
    print("=" * 60)
    contadores = {
        "Operadores aritmeticos": sum(t.is_arithmetic_operator() for t in tokens),
        "Operadores de comparacion": sum(t.is_comparison_operator() for t in tokens),
        "Operadores logicos": sum(t.is_logical_operator() for t in tokens),
        "Delimitadores": sum(t.is_delimiter() for t in tokens),
        "Simbolos de agrupacion": sum(t.is_grouping() for t in tokens),
        "Palabras clave de cierre": sum(t.is_closing_keyword() for t in tokens),
    }
    for nombre, cantidad in contadores.items():
        print(f"  {nombre:<28} {cantidad}")

    print("\n" + "=" * 60)
    print(" PRUEBA DE ERRORES LEXICOS (el escaneo continua)")
    print("=" * 60)
    esc_err = Scanner(CODIGO_CON_ERRORES)
    toks_err = esc_err.scan_tokens()
    print("Tokens reconocidos:", [t.type.name for t in toks_err])
    for e in esc_err.errores:
        print(" ", e)

    print("\n" + "=" * 60)
    print(" PRUEBAS DE LOS VALIDADORES")
    print("=" * 60)
    fallos = probar_validadores()

    print("\n" + "=" * 60)
    if fallos == 0:
        print(" RESULTADO: todas las pruebas pasaron correctamente.")
    else:
        print(f" RESULTADO: {fallos} prueba(s) fallaron.")
    print("=" * 60)


if __name__ == "__main__":
    main()
