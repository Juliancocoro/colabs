"""
Token.py
Clase Token con metodos auxiliares de validacion y clasificacion.
Cada metodo es independiente: se apoya solo en is_type() y en los
conjuntos de tipos definidos al inicio del modulo.
"""
from dataclasses import dataclass
from typing import Any

from TokenTypes import TokenType

# ---------------------------------------------------------------------------
# Conjuntos de tipos por categoria (una sola fuente de verdad)
# ---------------------------------------------------------------------------
OPERADORES_ARITMETICOS = frozenset({
    TokenType.SUMA, TokenType.RESTA, TokenType.MULTIPLICACION,
    TokenType.DIVISION, TokenType.MODULO,
})

OPERADORES_COMPARACION = frozenset({
    TokenType.IGUAL, TokenType.DIFERENTE, TokenType.MENOR,
    TokenType.MAYOR, TokenType.MENOR_IGUAL, TokenType.MAYOR_IGUAL,
})

OPERADORES_LOGICOS = frozenset({
    TokenType.AND, TokenType.OR, TokenType.NOT,
})

DELIMITADORES = frozenset({
    TokenType.COMA, TokenType.PUNTO, TokenType.PUNTO_COMA, TokenType.DOS_PUNTOS,
})

AGRUPACION = frozenset({
    TokenType.PAREN_IZQ, TokenType.PAREN_DER,
    TokenType.LLAVE_IZQ, TokenType.LLAVE_DER,
    TokenType.CORCHETE_IZQ, TokenType.CORCHETE_DER,
})

PALABRAS_CIERRE = frozenset({
    TokenType.FIN_SI, TokenType.FIN_MIENTRAS,
    TokenType.FIN_PARA, TokenType.FIN_REPETIR,
})

PALABRAS_CLAVE = frozenset({
    TokenType.SI, TokenType.ENTONCES, TokenType.SINO,
    TokenType.MIENTRAS, TokenType.PARA, TokenType.REPETIR,
    TokenType.FUNCION,
}) | PALABRAS_CIERRE


@dataclass
class Token:
    type: TokenType
    value: Any
    linea: int
    columna: int = 1
    posicion: int = 0

    # ------------------------------------------------------------------
    # Representacion
    # ------------------------------------------------------------------
    def __str__(self) -> str:
        return (f"Token({self.type.name}, {self.value!r}, "
                f"linea={self.linea}, col={self.columna})")

    def __repr__(self) -> str:
        return (f"Token(type={self.type}, value={self.value!r}, "
                f"linea={self.linea}, columna={self.columna}, "
                f"posicion={self.posicion})")

    def __eq__(self, other) -> bool:
        if not isinstance(other, Token):
            return False
        return self.type == other.type and self.value == other.value

    # ------------------------------------------------------------------
    # Validadores base
    # ------------------------------------------------------------------
    def is_type(self, token_type: TokenType) -> bool:
        return self.type == token_type

    def has_value(self, expected_value: Any) -> bool:
        return self.value == expected_value

    def matches(self, token_type: TokenType, value: Any = None) -> bool:
        if value is None:
            return self.is_type(token_type)
        return self.is_type(token_type) and self.has_value(value)

    # ------------------------------------------------------------------
    # Tipos comunes
    # ------------------------------------------------------------------
    def is_sentence(self) -> bool:
        return self.is_type(TokenType.SENTENCIA)

    def is_numeric(self) -> bool:
        return self.is_type(TokenType.NUMERO)

    def is_identifier(self) -> bool:
        return self.is_type(TokenType.ID)

    def is_string(self) -> bool:
        return self.is_type(TokenType.CADENA)

    def is_boolean(self) -> bool:
        return self.is_type(TokenType.BOOLEANO)

    def is_color(self) -> bool:
        return self.is_type(TokenType.COLOR)

    def is_direction(self) -> bool:
        return self.is_type(TokenType.DIRECCION)

    def is_eof(self) -> bool:
        return self.is_type(TokenType.EOF)

    def is_comment(self) -> bool:
        return self.is_type(TokenType.COMENTARIO)

    def is_newline(self) -> bool:
        return self.is_type(TokenType.NUEVA_LINEA)

    # ------------------------------------------------------------------
    # OPERADORES (aritmeticos, comparacion, logicos)
    # ------------------------------------------------------------------
    def is_arithmetic_operator(self) -> bool:
        """+  -  *  /  %"""
        return self.type in OPERADORES_ARITMETICOS

    def is_comparison_operator(self) -> bool:
        """==  !=  <  >  <=  >="""
        return self.type in OPERADORES_COMPARACION

    def is_logical_operator(self) -> bool:
        """y  o  !"""
        return self.type in OPERADORES_LOGICOS

    def is_assignment_operator(self) -> bool:
        """="""
        return self.is_type(TokenType.ASIGNACION)

    def is_operator(self) -> bool:
        """Cualquier operador (aritmetico, comparacion, logico o asignacion)."""
        return (self.is_arithmetic_operator()
                or self.is_comparison_operator()
                or self.is_logical_operator()
                or self.is_assignment_operator())

    # ------------------------------------------------------------------
    # DELIMITADORES Y AGRUPACION
    # ------------------------------------------------------------------
    def is_delimiter(self) -> bool:
        """,  .  ;  :"""
        return self.type in DELIMITADORES

    def is_grouping(self) -> bool:
        """(  )  {  }  [  ]"""
        return self.type in AGRUPACION

    def is_opening_symbol(self) -> bool:
        return self.type in (TokenType.PAREN_IZQ, TokenType.LLAVE_IZQ,
                             TokenType.CORCHETE_IZQ)

    def is_closing_symbol(self) -> bool:
        return self.type in (TokenType.PAREN_DER, TokenType.LLAVE_DER,
                             TokenType.CORCHETE_DER)

    # ------------------------------------------------------------------
    # PALABRAS CLAVE DE CIERRE (validadores especificos)
    # ------------------------------------------------------------------
    def is_fin_si(self) -> bool:
        return self.is_type(TokenType.FIN_SI)

    def is_fin_mientras(self) -> bool:
        return self.is_type(TokenType.FIN_MIENTRAS)

    def is_fin_para(self) -> bool:
        return self.is_type(TokenType.FIN_PARA)

    def is_fin_repetir(self) -> bool:
        return self.is_type(TokenType.FIN_REPETIR)

    def is_closing_keyword(self) -> bool:
        """Cualquiera de fin_si, fin_mientras, fin_para, fin_repetir."""
        return self.type in PALABRAS_CIERRE

    # ------------------------------------------------------------------
    # Palabras clave en general
    # ------------------------------------------------------------------
    def is_keyword(self) -> bool:
        return self.type in PALABRAS_CLAVE

    def is_if(self) -> bool:
        return self.is_type(TokenType.SI)

    def is_else(self) -> bool:
        return self.is_type(TokenType.SINO)

    def is_while(self) -> bool:
        return self.is_type(TokenType.MIENTRAS)

    def is_for(self) -> bool:
        return self.is_type(TokenType.PARA)

    def is_repeat(self) -> bool:
        return self.is_type(TokenType.REPETIR)
