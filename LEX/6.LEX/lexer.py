# ==============================================================
# lexer.py  —  Analisador Léxico  |  Compilador BobEnzo2026-1
# Equipe EQ04 — SENAI Cimatec  |  Compiladores 2026-1
# ==============================================================
#
# Tokens reconhecidos
# -------------------
#   Palavras reservadas : conforme RESERVED_WORDS em symtable.py
#   Identificadores     : variable    → [a-zA-Z_][a-zA-Z0-9_]*
#   Inteiros            : intConst    → [0-9]+
#   Reais               : realConst   → [0-9]+\.[0-9]+([eE][+-]?[0-9]+)?
#   Strings             : stringConst → "..."   (aspas duplas)
#   Caracteres          : charConst   → '.'    (aspas simples, 1 char)
#   Operadores          : := <= >= == != < > + - * / % #
#   Delimitadores       : ( ) [ ] { } ; , : ?
#   Comentários         : // até fim da linha  (descartados)
# =============================================================================

from symtable import Token, SymbolTable, RESERVED_WORDS


# ---------------------------------------------------------------------------
# Exceção de erro léxico
# ---------------------------------------------------------------------------
class LexerError(Exception):
    def __init__(self, mensagem: str, linha: int, coluna: int):
        super().__init__(f"ERRO LEXICO [{linha}:{coluna}] {mensagem}")
        self.mensagem = mensagem
        self.linha    = linha
        self.coluna   = coluna


# ---------------------------------------------------------------------------
# Analisador Léxico
# ---------------------------------------------------------------------------
class Lexer:
    """
    Realiza a análise léxica de um código-fonte BobEnzo2026-1.

    Uso básico
    ----------
        lex = Lexer(codigo_fonte, tabela_de_simbolos)
        tokens, erros = lex.tokenize()

    Ou token a token (para integração com o parser):
        tok = lex.next_token()   # retorna None ao chegar no EOF
    """

    SIMPLE_TOKENS = {
        "+": "+", "-": "-", "*": "*", "/": "/", "%": "%",
        "#": "#", "(": "(", ")": ")", "[": "[", "]": "]",
        "{": "{", "}": "}", ";": ";", ",": ",", "?": "?",
    }

    def __init__(self, source: str, symtable: SymbolTable):
        self.source   = source          # código-fonte completo
        self.symtable = symtable        # tabela de símbolos compartilhada
        self.pos      = 0               # posição corrente no source
        self.linha    = 1               # linha corrente (base 1)
        self.coluna   = 1               # coluna corrente (base 1)
        self.tokens: list[Token]       = []
        self.errors:  list[LexerError] = []

    # ------------------------------------------------------------------ #
    # Primitivos de leitura                                               #
    # ------------------------------------------------------------------ #

    def _ch(self) -> str | None:
        """Caractere corrente, ou None no EOF."""
        return self.source[self.pos] if self.pos < len(self.source) else None

    def _peek(self, offset: int = 1) -> str | None:
        """Espia o caractere em pos+offset sem avançar."""
        p = self.pos + offset
        return self.source[p] if p < len(self.source) else None

    def _advance(self) -> str:
        """Consome e retorna o caractere corrente; atualiza linha/coluna."""
        ch = self.source[self.pos]
        self.pos += 1
        if ch == "\n":
            self.linha  += 1
            self.coluna  = 1
        else:
            self.coluna += 1
        return ch

    # ------------------------------------------------------------------ #
    # Filtro de primeiro nível: espaços e comentários                     #
    # ------------------------------------------------------------------ #

    def _skip_whitespace(self):
        while self._ch() is not None and self._ch() in " \t\r\n":
            self._advance()

    def _skip_line_comment(self):
        """Descarta tudo até o fim da linha (inclusive)."""
        while self._ch() is not None and self._ch() != "\n":
            self._advance()

    # ------------------------------------------------------------------ #
    # Leitores de tokens individuais                                      #
    # ------------------------------------------------------------------ #

    def _read_identifier(self) -> Token:
        """Lê identificador ou palavra reservada."""
        lin, col = self.linha, self.coluna
        lexema = ""
        while self._ch() is not None and (self._ch().isalnum() or self._ch() == "_"):
            lexema += self._advance()

        if lexema in RESERVED_WORDS:
            classe = RESERVED_WORDS[lexema]
        else:
            classe = "variable"
            self.symtable.insert(lexema, classe, lin, col)

        return Token(classe, lexema, lin, col)

    def _read_number(self) -> Token:
        """Lê constante inteira ou real."""
        lin, col = self.linha, self.coluna
        lexema   = ""
        is_real  = False

        # Parte inteira
        while self._ch() is not None and self._ch().isdigit():
            lexema += self._advance()

        # Parte fracionária
        if self._ch() == "." and self._peek() is not None and self._peek().isdigit():
            is_real  = True
            lexema  += self._advance()                      # consome '.'
            while self._ch() is not None and self._ch().isdigit():
                lexema += self._advance()

        # Expoente opcional: e/E [+/-] dígitos
        if self._ch() is not None and self._ch() in ("e", "E"):
            is_real  = True
            lexema  += self._advance()                      # consome 'e'/'E'
            if self._ch() in ("+", "-"):
                lexema += self._advance()
            if self._ch() is None or not self._ch().isdigit():
                raise LexerError(
                    f"Expoente invalido na constante real '{lexema}'", lin, col
                )
            while self._ch() is not None and self._ch().isdigit():
                lexema += self._advance()

        return Token("realConst" if is_real else "intConst", lexema, lin, col)

    def _read_string(self) -> Token:
        """Lê constante de string entre aspas duplas."""
        lin, col = self.linha, self.coluna
        self._advance()                                     # consome '"' inicial
        lexema = ""
        while True:
            ch = self._ch()
            if ch is None:
                raise LexerError("String nao fechada antes do fim do arquivo", lin, col)
            if ch == "\n":
                raise LexerError("String nao fechada antes do fim da linha", lin, col)
            if ch == '"':
                self._advance()                             # consome '"' final
                break
            lexema += self._advance()
        return Token("stringConst", f'"{lexema}"', lin, col)

    def _read_char(self) -> Token:
        """Lê constante de caractere entre aspas simples (exatamente 1 char)."""
        lin, col = self.linha, self.coluna
        self._advance()                                     # consome "'" inicial
        if self._ch() is None or self._ch() == "\n":
            raise LexerError("Constante de caractere vazia ou invalida", lin, col)
        ch = self._advance()                                # o caractere
        if self._ch() != "'":
            raise LexerError(
                "Constante de caractere deve ter exatamente um caractere", lin, col
            )
        self._advance()                                     # consome "'" final
        return Token("charConst", f"'{ch}'", lin, col)

    def _read_operator(self, ch: str, lin: int, col: int) -> Token:
        """Lê operadores compostos e simples a partir do caractere atual."""
        if ch == ":":
            if self._ch() == "=":
                self._advance()
                return Token(":=", ":=", lin, col)
            return Token(":", ":", lin, col)

        if ch == "<":
            if self._ch() == "=":
                self._advance()
                return Token("<=", "<=", lin, col)
            return Token("<", "<", lin, col)

        if ch == ">":
            if self._ch() == "=":
                self._advance()
                return Token(">=", ">=", lin, col)
            return Token(">", ">", lin, col)

        if ch == "!":
            if self._ch() == "=":
                self._advance()
                return Token("!=", "!=", lin, col)
            raise LexerError("Operador invalido: '!' sem '='", lin, col)

        if ch == "=":
            if self._ch() == "=":
                self._advance()
                return Token("==", "==", lin, col)
            raise LexerError("Operador invalido: '=' sem '='", lin, col)

        if ch in self.SIMPLE_TOKENS:
            return Token(self.SIMPLE_TOKENS[ch], ch, lin, col)

        raise LexerError(f"Caractere invalido: '{ch}'", lin, col)

    # ------------------------------------------------------------------ #
    # Interface principal                                                  #
    # ------------------------------------------------------------------ #

    def next_token(self) -> Token | None:
        """
        Retorna o próximo token do fonte.
        Retorna None ao atingir o EOF.
        Levanta LexerError para caracteres inválidos.
        """
        while True:
            self._skip_whitespace()

            ch = self._ch()
            if ch is None:
                return None                                 # EOF

            lin, col = self.linha, self.coluna

            # ── Comentário de linha ──────────────────────────────────── #
            if ch == "/" and self._peek() == "/":
                self._advance()
                self._advance()
                self._skip_line_comment()
                continue                                    # próxima iteração

            # ── Identificador / Palavra reservada ────────────────────── #
            if ch.isalpha() or ch == "_":
                return self._read_identifier()

            # ── Número ───────────────────────────────────────────────── #
            if ch.isdigit():
                return self._read_number()

            # ── Constante de string ───────────────────────────────────  #
            if ch == '"':
                return self._read_string()

            # ── Constante de caractere ────────────────────────────────  #
            if ch == "'":
                return self._read_char()

            # ── Operadores / Delimitadores ────────────────────────────  #
            self._advance()                                 # consome ch
            return self._read_operator(ch, lin, col)

    # ------------------------------------------------------------------ #

    def tokenize(self) -> tuple[list[Token], list[LexerError]]:
        """
        Percorre o fonte completo, coletando todos os tokens.
        Erros léxicos são registrados em self.errors e a análise continua.
        Retorna (lista_de_tokens, lista_de_erros).
        """
        while True:
            try:
                tok = self.next_token()
                if tok is None:
                    break
                self.tokens.append(tok)
            except LexerError as err:
                self.errors.append(err)
                # Tenta recuperar avançando um caractere
                if self.pos < len(self.source):
                    self._advance()
        return self.tokens, self.errors

    # ------------------------------------------------------------------ #

    def generate_lex(self, source_filename: str) -> str:
        """
        Gera o relatório .LEX como string a partir dos tokens já coletados.
        Deve ser chamado após tokenize().
        """
        sep = "-" * 70
        lines = [
            sep,
            f"  Analisador Lexico — BobEnzo2026-1             EQ04",
            f"  Arquivo: {source_filename}",
            sep,
            f"  {'Linha':>5}  {'Coluna':>6}  {'Classe':<20}  Lexema",
            sep,
        ]

        for tok in self.tokens:
            lines.append(
                f"  {tok.linha:>5}  {tok.coluna:>6}  {tok.classe:<20}  {tok.lexema}"
            )

        lines.append(sep)

        if self.errors:
            lines.append(f"  ERROS LEXICOS ({len(self.errors)}):")
            for err in self.errors:
                lines.append(f"    {err}")
            lines.append(sep)

        lines.append(f"  Total de tokens reconhecidos : {len(self.tokens)}")
        lines.append(f"  Total de erros lexicos       : {len(self.errors)}")
        lines.append(sep)

        return "\n".join(lines)
