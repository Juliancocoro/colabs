"""
Scanner.py
Analizador lexico con gestion de errores integrada.
Ya no lanza excepciones directas: reporta al ErrorHandler inyectado.
"""
from typing import Dict, List, Optional

from TokenTypes import TokenType
from Token import Token
from error_handler import ErrorHandler


class Scanner:
    def __init__(self, fuente: str,
                 error_handler: Optional[ErrorHandler] = None):
        self.fuente = fuente
        self.tokens: List[Token] = []

        self.inicio = 0
        self.actual = 0
        self.linea = 1
        self.columna = 1
        self.linea_inicio = 1
        self.col_inicio = 1

        # Inyeccion del manejador de errores
        self.error_handler = (error_handler if error_handler is not None
                              else ErrorHandler())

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
        c = self.advance()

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
        elif c == ',':
            self.add_token(TokenType.COMA)
        elif c == '.':
            self.add_token(TokenType.PUNTO)
        elif c == ';':
            self.add_token(TokenType.PUNTO_COMA)
        elif c == ':':
            self.add_token(TokenType.DOS_PUNTOS)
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
        elif c == '+':
            self.add_token(TokenType.SUMA)
        elif c == '-':
            self.add_token(TokenType.RESTA)
        elif c == '*':
            self.add_token(TokenType.MULTIPLICACION)
        elif c == '%':
            self.add_token(TokenType.MODULO)
        elif c == '/':
            if self.match('/'):
                while self.peek() != '\n' and not self.is_at_end():
                    self.advance()
            else:
                self.add_token(TokenType.DIVISION)
        elif c in ' \t\r':
            pass
        elif c == '\n':
            self.add_token(TokenType.NUEVA_LINEA)
            self.linea += 1
            self.columna = 1
        elif c == '"':
            self.string()
        elif c.isdigit():
            self.number()
        elif c.isalpha() or c == '_':
            self.identifier()
        else:
            # En lugar de lanzar una excepcion, se reporta al error_handler
            self.error_handler.report_unknown_char(
                c, self.linea_inicio, self.col_inicio, self.inicio)

    # ------------------------------------------------------------------
    # Lexemas compuestos
    # ------------------------------------------------------------------
    def number(self) -> None:
        while self.peek().isdigit():
            self.advance()

        if self.peek() == '.' and self.peek_next().isdigit():
            self.advance()
            while self.peek().isdigit():
                self.advance()

        # Numero pegado a letras (ej. 12abc): lexema invalido
        if self.peek().isalpha() or self.peek() == '_':
            while self.peek().isalnum() or self.peek() == '_':
                self.advance()
            texto = self.fuente[self.inicio:self.actual]
            self.error_handler.report_invalid_number(
                texto, self.linea_inicio, self.col_inicio, self.inicio)
            return

        texto = self.fuente[self.inicio:self.actual]
        if len(texto) > 1 and texto[0] == '0' and texto[1].isdigit():
            self.error_handler.report_leading_zeros(
                texto, self.linea_inicio, self.col_inicio, self.inicio)

        valor = float(texto) if '.' in texto else int(texto)
        self.add_token(TokenType.NUMERO, valor)

    def string(self) -> None:
        """Procesa una cadena entre comillas dobles (una sola linea)."""
        validos = {'n': '\n', 't': '\t', 'r': '\r', '"': '"', '\\': '\\'}
        caracteres: List[str] = []

        while self.peek() != '"' and self.peek() != '\n' and not self.is_at_end():
            if self.peek() == '\\':
                col_esc = self.columna
                pos_esc = self.actual
                self.advance()                        # consume '\'
                siguiente = self.peek()
                if siguiente in validos:
                    self.advance()
                    caracteres.append(validos[siguiente])
                elif siguiente != '\n' and not self.is_at_end():
                    self.error_handler.report_invalid_escape(
                        '\\' + siguiente, self.linea, col_esc, pos_esc)
                    caracteres.append('\\')
                else:
                    caracteres.append('\\')
            else:
                caracteres.append(self.advance())

        if self.peek() != '"':
            # Fin de linea o de archivo sin comilla de cierre
            self.error_handler.report_unterminated_string(
                self.linea_inicio, self.col_inicio, self.inicio)
            return

        self.advance()                                # comilla de cierre
        self.add_token(TokenType.CADENA, ''.join(caracteres))

    def identifier(self) -> None:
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
            type=token_type, value=value,
            linea=self.linea_inicio, columna=self.col_inicio,
            posicion=self.inicio))

    def advance(self) -> str:
        if self.is_at_end():
            return '\0'
        c = self.fuente[self.actual]
        self.actual += 1
        self.columna += 1
        return c

    def match(self, esperado: str) -> bool:
        if self.is_at_end() or self.fuente[self.actual] != esperado:
            return False
        self.actual += 1
        self.columna += 1
        return True

    def peek(self) -> str:
        if self.is_at_end():
            return '\0'
        return self.fuente[self.actual]

    def peek_next(self) -> str:
        if self.actual + 1 >= len(self.fuente):
            return '\0'
        return self.fuente[self.actual + 1]

    def is_at_end(self) -> bool:
        return self.actual >= len(self.fuente)
