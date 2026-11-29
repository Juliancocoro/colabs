"""
Scanner.py
Analizador lexico (escaner) del pseudocodigo.
Convierte el codigo fuente en una lista de Token.
"""
from typing import Dict, List, Optional

from TokenTypes import TokenType
from Token import Token


class Scanner:
    def __init__(self, fuente: str):
        self.fuente = fuente
        self.tokens: List[Token] = []
        self.errores: List[str] = []

        self.inicio = 0          # indice donde empieza el lexema actual
        self.actual = 0          # indice del siguiente caracter a leer
        self.linea = 1
        self.columna = 1         # columna del siguiente caracter a leer
        self.linea_inicio = 1    # linea donde empezo el lexema actual
        self.col_inicio = 1      # columna donde empezo el lexema actual

        # Palabras clave y su TokenType (incluye las de cierre)
        self.keywords: Dict[str, TokenType] = {
            'si': TokenType.SI,
            'sino': TokenType.SINO,
            'entonces': TokenType.ENTONCES,
            'fin_si': TokenType.FIN_SI,
            'mientras': TokenType.MIENTRAS,
            'fin_mientras': TokenType.FIN_MIENTRAS,
            'para': TokenType.PARA,
            'fin_para': TokenType.FIN_PARA,
            'repetir': TokenType.REPETIR,
            'fin_repetir': TokenType.FIN_REPETIR,
            'funcion': TokenType.FUNCION,
            'verdadero': TokenType.BOOLEANO,
            'falso': TokenType.BOOLEANO,
            'y': TokenType.AND,
            'o': TokenType.OR,
        }

        self.turtle_instructions = {
            'avanzar', 'retroceder', 'derecha', 'izquierda', 'posicionar',
            'poner_x', 'poner_y', 'circulo', 'velocidad', 'bajar_lapiz',
            'levantar_lapiz', 'grosor_lapiz', 'color_lapiz', 'rellenar_color',
            'comenzar_relleno', 'terminar_relleno', 'reiniciar', 'limpiar',
            'escribir', 'mostrar_tortuga', 'ocultar_tortuga', 'forma',
            'posicion', 'coord_x', 'coord_y', 'direccion', 'distancia',
            'grados', 'radianes', 'esta_bajado', 'color', 'es_visible',
            'girar', 'grosor', 'rotulo',
        }

        self.colors = {
            'rojo', 'azul', 'verde', 'amarillo', 'negro', 'blanco',
            'naranja', 'morado', 'rosa', 'gris', 'marron', 'cyan',
        }

        self.directions = {'norte', 'sur', 'este', 'oeste'}

    # ------------------------------------------------------------------
    # Bucle principal
    # ------------------------------------------------------------------
    def scan_tokens(self) -> List[Token]:
        """Escanea todo el codigo fuente y devuelve la lista de tokens."""
        while not self.is_at_end():
            self.inicio = self.actual
            self.linea_inicio = self.linea
            self.col_inicio = self.columna
            self.scan_token()

        self.inicio = self.actual
        self.linea_inicio = self.linea
        self.col_inicio = self.columna
        self.add_token(TokenType.EOF, "")
        return self.tokens

    def scan_token(self) -> None:
        """Procesa el siguiente simbolo."""
        c = self.advance()

        # --- Simbolos de agrupacion ---
        if c == '(':
            self.add_token(TokenType.PAREN_IZQ)
        elif c == ')':
            self.add_token(TokenType.PAREN_DER)
        elif c == '{':
            self.add_token(TokenType.LLAVE_IZQ)
        elif c == '}':
            self.add_token(TokenType.LLAVE_DER)
        elif c == '[':
            self.add_token(TokenType.CORCHETE_IZQ)
        elif c == ']':
            self.add_token(TokenType.CORCHETE_DER)

        # --- Delimitadores ---
        elif c == ',':
            self.add_token(TokenType.COMA)
        elif c == '.':
            self.add_token(TokenType.PUNTO)
        elif c == ';':
            self.add_token(TokenType.PUNTO_COMA)
        elif c == ':':
            self.add_token(TokenType.DOS_PUNTOS)

        # --- Operadores de uno o dos caracteres ---
        elif c == '=':
            self.add_token(TokenType.IGUAL if self.match('=')
                           else TokenType.ASIGNACION)
        elif c == '!':
            self.add_token(TokenType.DIFERENTE if self.match('=')
                           else TokenType.NOT)
        elif c == '<':
            self.add_token(TokenType.MENOR_IGUAL if self.match('=')
                           else TokenType.MENOR)
        elif c == '>':
            self.add_token(TokenType.MAYOR_IGUAL if self.match('=')
                           else TokenType.MAYOR)

        # --- Operadores aritmeticos ---
        elif c == '+':
            self.add_token(TokenType.SUMA)
        elif c == '-':
            self.add_token(TokenType.RESTA)
        elif c == '*':
            self.add_token(TokenType.MULTIPLICACION)
        elif c == '%':
            self.add_token(TokenType.MODULO)
        elif c == '/':
            if self.match('/'):                      # comentario de linea
                while self.peek() != '\n' and not self.is_at_end():
                    self.advance()
            else:
                self.add_token(TokenType.DIVISION)

        # --- Espacios y saltos de linea ---
        elif c in ' \t\r':
            pass
        elif c == '\n':
            self.add_token(TokenType.NUEVA_LINEA)
            self.linea += 1
            self.columna = 1

        # --- Literales e identificadores ---
        elif c == '"':
            self.string()
        elif c.isdigit():
            self.number()
        elif c.isalpha() or c == '_':
            self.identifier()

        # --- Caracter desconocido: se reporta y el escaneo continua ---
        else:
            self.errores.append(
                f"[Error Lexico L001] Caracter no reconocido '{c}' "
                f"(linea {self.linea_inicio}, columna {self.col_inicio})")

    # ------------------------------------------------------------------
    # Lexemas compuestos
    # ------------------------------------------------------------------
    def number(self) -> None:
        """Procesa un numero (entero o decimal)."""
        while self.peek().isdigit():
            self.advance()

        if self.peek() == '.' and self.peek_next().isdigit():
            self.advance()                           # consume el punto
            while self.peek().isdigit():
                self.advance()

        texto = self.fuente[self.inicio:self.actual]
        valor = float(texto) if '.' in texto else int(texto)
        self.add_token(TokenType.NUMERO, valor)

    def string(self) -> None:
        """Procesa una cadena de texto entre comillas dobles."""
        while self.peek() != '"' and not self.is_at_end():
            if self.peek() == '\n':
                self.linea += 1
                self.columna = 0     # advance() lo deja en 1 tras el salto
            self.advance()

        if self.is_at_end():
            self.errores.append(
                f"[Error Lexico L002] Cadena sin terminar "
                f"(linea {self.linea_inicio}, columna {self.col_inicio})")
            return

        self.advance()                               # comilla de cierre
        valor = self.fuente[self.inicio + 1:self.actual - 1]
        self.add_token(TokenType.CADENA, valor)

    def identifier(self) -> None:
        """Procesa un identificador o palabra clave."""
        while self.peek().isalnum() or self.peek() == '_':
            self.advance()

        texto = self.fuente[self.inicio:self.actual]

        if texto in self.keywords:
            tipo = self.keywords[texto]
            if tipo == TokenType.BOOLEANO:
                self.add_token(tipo, texto == 'verdadero')
            else:
                self.add_token(tipo, texto)
        elif texto in self.turtle_instructions:
            self.add_token(TokenType.SENTENCIA, texto)
        elif texto in self.colors:
            self.add_token(TokenType.COLOR, texto)
        elif texto in self.directions:
            self.add_token(TokenType.DIRECCION, texto)
        else:
            self.add_token(TokenType.ID, texto)

    # ------------------------------------------------------------------
    # Utilidades de lectura
    # ------------------------------------------------------------------
    def add_token(self, token_type: TokenType, value=None) -> None:
        if value is None:
            value = self.fuente[self.inicio:self.actual]
        self.tokens.append(Token(
            type=token_type,
            value=value,
            linea=self.linea_inicio,
            columna=self.col_inicio,
            posicion=self.inicio,
        ))

    def advance(self) -> str:
        """Devuelve el siguiente caracter y avanza."""
        if self.is_at_end():
            return '\0'
        c = self.fuente[self.actual]
        self.actual += 1
        self.columna += 1
        return c

    def match(self, esperado: str) -> bool:
        """Consume el siguiente caracter solo si coincide con el esperado."""
        if self.is_at_end() or self.fuente[self.actual] != esperado:
            return False
        self.actual += 1
        self.columna += 1
        return True

    def peek(self) -> str:
        """Mira el siguiente caracter sin consumirlo."""
        if self.is_at_end():
            return '\0'
        return self.fuente[self.actual]

    def peek_next(self) -> str:
        """Mira dos caracteres adelante sin consumir."""
        if self.actual + 1 >= len(self.fuente):
            return '\0'
        return self.fuente[self.actual + 1]

    def is_at_end(self) -> bool:
        return self.actual >= len(self.fuente)
