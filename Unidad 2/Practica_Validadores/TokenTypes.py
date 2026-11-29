"""
TokenTypes.py
Catalogo de tipos de token del lenguaje (pseudocodigo estilo Turtle).
"""
from enum import Enum, auto


class TokenType(Enum):
    # Instrucciones de Turtle
    SENTENCIA = auto()

    # Tipos de datos primitivos
    NUMERO = auto()
    CADENA = auto()
    BOOLEANO = auto()

    # Delimitadores
    COMA = auto()
    DOS_PUNTOS = auto()
    PUNTO = auto()
    PUNTO_COMA = auto()

    # Operadores aritmeticos
    SUMA = auto()
    RESTA = auto()
    MULTIPLICACION = auto()
    DIVISION = auto()
    MODULO = auto()
    ASIGNACION = auto()

    # Operadores de comparacion
    IGUAL = auto()
    DIFERENTE = auto()
    MENOR = auto()
    MAYOR = auto()
    MENOR_IGUAL = auto()
    MAYOR_IGUAL = auto()

    # Operadores logicos
    AND = auto()
    OR = auto()
    NOT = auto()

    # Estructuras de control (apertura y cierre)
    SI = auto()
    ENTONCES = auto()
    SINO = auto()
    FIN_SI = auto()
    MIENTRAS = auto()
    FIN_MIENTRAS = auto()
    PARA = auto()
    FIN_PARA = auto()
    REPETIR = auto()
    FIN_REPETIR = auto()

    # Simbolos de agrupacion
    LLAVE_IZQ = auto()
    LLAVE_DER = auto()
    CORCHETE_IZQ = auto()
    CORCHETE_DER = auto()
    PAREN_IZQ = auto()
    PAREN_DER = auto()

    # Identificadores y funciones
    ID = auto()
    FUNCION = auto()

    # Literales especiales
    COLOR = auto()
    DIRECCION = auto()

    # Control
    NUEVA_LINEA = auto()
    COMENTARIO = auto()
    EOF = auto()
