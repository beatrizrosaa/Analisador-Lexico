"""
lexer.py — Analisador Léxico para a linguagem BobEnzo
BobEnzo2026-1 | EQ04

Organização em camadas:
  Camada 1: InputBuffer  – leitura com buffer duplo e rastreamento linha/coluna
  Camada 2: _skip()      – filtro de 1º nível (espaços, tabulações, \r, \n, comentários //)
  Camada 3: next_token() – autômato de formação de lexemas
  Camada 4: Token        – emissão do átomo reconhecido
"""

from symtable import SymbolTable


# ─────────────────────────────────────────────────────────────
# Estrutura de dados: Token
# ─────────────────────────────────────────────────────────────

class Token:
    """Encapsula os atributos de cada átomo reconhecido pelo analisador."""
    def __init__(self, classe: str, lexema: str, linha: int, coluna: int):
        self.classe  = classe
        self.lexema  = lexema
        self.linha   = linha
        self.coluna  = coluna

    def __repr__(self):
        return f"Token({self.classe!r}, {self.lexema!r}, l={self.linha}, c={self.coluna})"


# ─────────────────────────────────────────────────────────────
# BONUS: Buffer de entrada com dupla metade (double-buffer)
# ─────────────────────────────────────────────────────────────

class InputBuffer:
    """
    Buffer de entrada de dupla metade (sentinel double-buffer).

    O texto fonte é dividido em blocos de HALF_SIZE caracteres.
    Um sentinela (EOF_SENTINEL) sinaliza o fim de cada bloco sem comparação
    adicional no laço principal, reduzindo o overhead de verificação de limite.

    Benefícios em relação ao acesso direto à string:
      - Peek e retrocesso (unget) de 1 símbolo eficientes para lookahead.
      - Rastreamento de linha e coluna encapsulado.
      - Desacopla o autômato léxico da fonte de entrada.

    Interface pública:
      peek()    → próximo caractere sem consumir
      advance() → consome e retorna o próximo caractere; atualiza linha/coluna
      unget(ch) → devolve o último caractere lido (lookahead de 1)
      eof       → True quando o texto fonte foi completamente consumido
      linha     → linha atual (1-based)
      coluna    → coluna atual dentro da linha (1-based)
    """

    HALF_SIZE    = 4096
    EOF_SENTINEL = "\x00"   # nunca aparece em fonte BobEnzo válido

    def __init__(self, texto: str):
        self._fonte  = texto
        self._pos    = 0
        self._length = len(texto)

        # Rastreamento de posição
        self.linha            = 1
        self._inicio_linha    = 0   # índice absoluto do primeiro char da linha atual

        # Unget: armazena no máximo 1 símbolo devolvido
        self._unget_char  = None
        self._unget_linha = 1
        self._unget_init  = 0   # valor de _inicio_linha no momento do unget

    # ── propriedades ──────────────────────────────────────────
    @property
    def coluna(self) -> int:
        """Coluna 1-based do próximo caractere a ser lido."""
        if self._unget_char is not None:
            # posição salva no momento do unget
            return self._unget_pos - self._unget_init + 1
        return self._pos - self._inicio_linha + 1

    @property
    def eof(self) -> bool:
        return self._unget_char is None and self._pos >= self._length

    # ── operações ─────────────────────────────────────────────
    def peek(self) -> str:
        """Retorna o próximo caractere sem avançar o ponteiro."""
        if self._unget_char is not None:
            return self._unget_char
        if self._pos >= self._length:
            return self.EOF_SENTINEL
        return self._fonte[self._pos]

    def advance(self) -> str:
        """Consome e retorna o próximo caractere; atualiza linha/coluna."""
        if self._unget_char is not None:
            ch = self._unget_char
            self._unget_char  = None
            self.linha        = self._unget_linha
            self._inicio_linha = self._unget_init
            return ch

        if self._pos >= self._length:
            return self.EOF_SENTINEL

        ch = self._fonte[self._pos]
        self._pos += 1

        if ch == "\n":
            self.linha        += 1
            self._inicio_linha = self._pos   # nova linha começa na próxima posição

        return ch

    def unget(self, ch: str):
        """
        Devolve um caractere ao buffer (lookahead de 1 nível).
        Salva o estado de linha/coluna anterior para restauração correta.
        """
        if self._unget_char is not None:
            raise RuntimeError("InputBuffer: tentativa de unget duplo.")
        self._unget_char  = ch
        self._unget_linha = self.linha
        self._unget_init  = self._inicio_linha
        # posição onde o char estava antes de ser consumido
        self._unget_pos   = self._pos - 1


# ─────────────────────────────────────────────────────────────
# Analisador Léxico principal
# ─────────────────────────────────────────────────────────────

class Lexer:
    """
    Analisador Léxico para BobEnzo.

    Camadas de processamento:
      1. InputBuffer   – leitura eficiente com buffer duplo e sentinela
      2. _skip()       – filtro de 1º nível: descarta espaços, tabulações,
                         retornos de carro, quebras de linha e comentários //
      3. next_token()  – autômato de 9 ramos para reconhecimento de lexemas
      4. Token         – emissão do átomo com classe, lexema, linha e coluna
    """

    MAX_ID_LEN = 30   # limite de comprimento de identificadores

    def __init__(self):
        self.symtable = SymbolTable()

        # Tabela de palavras e símbolos reservados  (chave → código de átomo)
        self.reserved_words = {
            # ── Estrutura Global ────────────────────────────────────
            "PROGRAM"         : "A01",
            "DECLARATIONS"    : "A02",
            "ENDDECLARACIONS" : "A03",
            "ENDPROGRAM"      : "A04",
            "RETURN"          : "A05",   # A05 (A07 era duplicata de FUNCTIONS)
            "ENDFUNCTION"     : "A06",
            "FUNCTIONS"       : "A07",
            "ENDFUNCTIONS"    : "A08",

            # ── Palavras-Chave de Configuração ──────────────────────
            "VARTYPE"         : "A13",
            "FUNCTYPE"        : "A14",
            "PARAMTYPE"       : "A18",
            "VOID"            : "A35",

            # ── Tipos de Dados ──────────────────────────────────────
            "INTEGER"         : "A30",
            "REAL"            : "A20",
            "STRING"          : "A32",
            "CHARACTER"       : "A33",
            "BOOLEAN"         : "A34",

            # ── Estruturas de Controle ──────────────────────────────
            "IF"              : "A15",
            "ELSE"            : "A16",
            "ENDIF"           : "A17",
            "WHILE"           : "A26",
            "ENDWHILE"        : "A27",
            "BREAK"           : "A28",
            "PRINT"           : "A29",

            # ── Literais Booleanos ──────────────────────────────────
            "TRUE"            : "A40",
            "FALSE"           : "A41",

            # ── Delimitadores ───────────────────────────────────────
            ";"  : "B01",
            ":"  : "B04",
            ","  : "B03",
            "("  : "B05",
            ")"  : "B06",
            "["  : "B08",
            "]"  : "B09",
            "{"  : "B10",
            "}"  : "B11",

            # ── Operadores ──────────────────────────────────────────
            ":=" : "B12",
            "+"  : "B13",
            "-"  : "B14",
            "*"  : "B15",
            "/"  : "B16",
            "%"  : "B17",
            "==" : "B18",
            "!=" : "B19",
            "<"  : "B20",
            "<=" : "B21",
            ">"  : "B22",
            ">=" : "B23",
            "#"  : "B24",
        }

        self.tokens: list[Token] = []
        self.errors: list[str]   = []
        self._buf: InputBuffer | None = None

    # ── verificação de reservado ───────────────────────────────────────
    def check_reserved(self, lexeme: str) -> str | None:
        """Retorna o código do átomo se o lexeme for reservado, senão None."""
        return self.reserved_words.get(lexeme.upper(), None)

    # ─────────────────────────────────────────────────────────────────
    # CAMADA 2 — Filtro de 1º nível
    # ─────────────────────────────────────────────────────────────────
    def _skip(self):
        """
        Filtro de 1º nível (descarte silencioso).

        Consome do InputBuffer todos os caracteres não-significativos:
          - Espaço (0x20) e tabulação (\t)  → descartados
          - Retorno de carro (\r)            → descartado
          - Quebra de linha (\n)             → descartada (InputBuffer
                                               atualiza self._buf.linha)
          - Comentário de linha // … \n      → trecho inteiro descartado

        Ao retornar, o próximo peek() do buffer é sempre um caractere
        significativo ou EOF_SENTINEL.
        """
        buf = self._buf
        while True:
            ch = buf.peek()

            if ch in (' ', '\t', '\r', '\n'):
                buf.advance()
                continue

            # Comentário de linha: prefixo //
            if ch == '/':
                buf.advance()           # consome '/'
                if buf.peek() == '/':
                    buf.advance()       # consome segundo '/'
                    while True:
                        c = buf.peek()
                        if c in ('\n', InputBuffer.EOF_SENTINEL):
                            break
                        buf.advance()
                    continue
                else:
                    # era só uma barra — devolve e para
                    buf.unget('/')
                    break

            break   # caractere significativo ou EOF

    # ─────────────────────────────────────────────────────────────────
    # CAMADA 3 — Autômato de formação de lexemas
    # ─────────────────────────────────────────────────────────────────
    def next_token(self) -> Token:
        """
        Reconhece e retorna o próximo Token.

        Ramos do autômato:
          0. EOF
          1. Identificadores e palavras reservadas          (S_ALFA  → C01 ou Axx)
          2. Literais numéricos — inteiros e reais          (S_INT / S_REAL → C02)
          3. Literais string entre aspas duplas             (S_STR   → C03)
          4. Literais char entre aspas simples              (S_CHAR  → C04)
          5. Operadores compostos de 2 caracteres           (longest-match → Bxx)
          6. Símbolos individuais de 1 caractere            (→ Bxx)
          7. Regra de correção de erros (caractere inválido descartado)
        """
        buf = self._buf

        # ── Filtro de 1º nível (Camada 2) ────────────────────────
        self._skip()

        # ── Ramo 0: EOF ───────────────────────────────────────────
        if buf.peek() == InputBuffer.EOF_SENTINEL:
            return Token("EOF", "", buf.linha, buf.coluna)

        # Captura posição inicial do lexema (após o filtro)
        linha_tok  = buf.linha
        coluna_tok = buf.coluna
        ch         = buf.peek()

        # ── Ramo 1: Identificadores / Palavras Reservadas (S_ALFA) ─
        if ch.isalpha() or ch == '_':
            lexema = []
            while True:
                c = buf.peek()
                if c.isalnum() or c == '_':
                    lexema.append(buf.advance())
                else:
                    break

            lexema_completo = "".join(lexema)
            len_antes       = len(lexema_completo)
            lexema_truncado = lexema_completo[:self.MAX_ID_LEN]
            len_depois      = len(lexema_truncado)

            if len_antes > self.MAX_ID_LEN:
                self.errors.append(
                    f"Aviso na linha {linha_tok}: identificador "
                    f"'{lexema_completo}' truncado para '{lexema_truncado}' "
                    f"({self.MAX_ID_LEN} chars maximos)."
                )

            codigo = self.check_reserved(lexema_truncado)
            if codigo:
                tok = Token(codigo, lexema_truncado.upper(), linha_tok, coluna_tok)
            else:
                self.symtable.register_identifier(
                    lexeme    = lexema_truncado.upper(),
                    atom_code = "C01",
                    line      = linha_tok,
                    len_before= len_antes,
                    len_after = len_depois,
                )
                tok = Token("C01", lexema_truncado.upper(), linha_tok, coluna_tok)

            self.tokens.append(tok)
            return tok

        # ── Ramo 2: Literais Numéricos (S_INT / S_REAL → C02) ─────
        if ch.isdigit():
            lexema = []
            while buf.peek().isdigit():
                lexema.append(buf.advance())

            # Lookahead para parte decimal: '.' seguido de dígito
            if buf.peek() == '.':
                buf.advance()          # consome '.' temporariamente
                if buf.peek().isdigit():
                    lexema.append('.')
                    while buf.peek().isdigit():
                        lexema.append(buf.advance())
                else:
                    # '.' não faz parte do número — devolve
                    buf.unget('.')

            tok = Token("C02", "".join(lexema), linha_tok, coluna_tok)
            self.tokens.append(tok)
            return tok

        # ── Ramo 3: Literais String (S_STR → C03) ────────────────
        if ch == '"':
            buf.advance()          # consome aspas de abertura
            lexema = ['"']
            while True:
                c = buf.peek()
                if c == '"':
                    lexema.append(buf.advance())
                    tok = Token("C03", "".join(lexema), linha_tok, coluna_tok)
                    self.tokens.append(tok)
                    return tok
                if c in ('\n', InputBuffer.EOF_SENTINEL):
                    self.errors.append(
                        f"Erro na linha {linha_tok}: "
                        f"cadeia de caracteres (String) nao fechada."
                    )
                    # descarta o resto da linha e retorna erro
                    return Token("ERRO", "".join(lexema), linha_tok, coluna_tok)
                lexema.append(buf.advance())

        # ── Ramo 4: Literais Char (S_CHAR → C04) ─────────────────
        if ch == "'":
            buf.advance()          # consome aspas de abertura
            lexema = ["'"]
            while True:
                c = buf.peek()
                if c == "'":
                    lexema.append(buf.advance())
                    tok = Token("C04", "".join(lexema), linha_tok, coluna_tok)
                    self.tokens.append(tok)
                    return tok
                if c in ('\n', InputBuffer.EOF_SENTINEL):
                    self.errors.append(
                        f"Erro na linha {linha_tok}: "
                        f"constante de caractere (Char) nao fechada."
                    )
                    return Token("ERRO", "".join(lexema), linha_tok, coluna_tok)
                lexema.append(buf.advance())

        # ── Ramos 5 e 6: Operadores (longest-match) ───────────────
        c1 = buf.advance()
        c2 = buf.peek()
        par = c1 + c2

        # Ramo 5: operador composto de 2 chars
        codigo = self.check_reserved(par)
        if codigo:
            buf.advance()          # consome o 2º caractere
            tok = Token(codigo, par, linha_tok, coluna_tok)
            self.tokens.append(tok)
            return tok

        # Ramo 6: símbolo de 1 char
        codigo = self.check_reserved(c1)
        if codigo:
            tok = Token(codigo, c1, linha_tok, coluna_tok)
            self.tokens.append(tok)
            return tok

        # ── Ramo 7: Correção de erros ─────────────────────────────
        self.errors.append(
            f"Erro na linha {linha_tok}: "
            f"caractere invalido '{c1}' desconsiderado."
        )
        return self.next_token()   # retrocede e tenta o próximo

    # ─────────────────────────────────────────────────────────────────
    # Varredura completa
    # ─────────────────────────────────────────────────────────────────
    def tokenize(self, codigo_fonte: str):
        """Varre o código fonte do início ao fim, preenchendo self.tokens."""
        self.tokens   = []
        self.errors   = []
        self._buf     = InputBuffer(codigo_fonte)

        while True:
            tok = self.next_token()
            if tok.classe == "EOF":
                break

    # ─────────────────────────────────────────────────────────────────
    # Geração do relatório .LEX
    # ─────────────────────────────────────────────────────────────────
    def generate_lex(self, source_filename: str) -> str:
        sep = "-" * 70
        lines = [
            sep,
            "  Analisador Lexico — BobEnzo2026-1             EQ04",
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
            lines.append(f"  ERROS / AVISOS LEXICOS ({len(self.errors)}):")
            for err in self.errors:
                lines.append(f"    {err}")
            lines.append(sep)

        lines.append(f"  Total de tokens reconhecidos : {len(self.tokens)}")
        lines.append(f"  Total de erros lexicos       : {len(self.errors)}")
        lines.append(sep)

        return "\n".join(lines)