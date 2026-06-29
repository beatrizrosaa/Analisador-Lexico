"""Analisador léxico da linguagem BobEnzo."""

from symtable import SymbolTable

class Token:
    """Representa um átomo reconhecido pelo lexer."""

    def __init__(
        self,
        classe: str,
        lexema: str,
        linha: int,
        coluna: int,
        indice_tab: int | None = None,
    ):
        """Inicializa os dados básicos do token."""
        self.classe     = classe
        self.lexema     = lexema
        self.linha      = linha
        self.coluna     = coluna
        self.indice_tab = indice_tab

    def __repr__(self):
        """Retorna uma representação útil para depuração."""
        return (
            f"Token({self.classe!r}, {self.lexema!r}, "
            f"l={self.linha}, c={self.coluna}, tab={self.indice_tab})"
        )

class InputBuffer:
    """Lê o arquivo por double buffer e mantém linha/coluna."""

    HALF_SIZE    = 4096
    EOF_SENTINEL = "\x00"

    def __init__(self, caminho_arquivo: str):
        """Abre o arquivo e carrega a primeira metade do buffer."""
        self._arquivo = open(caminho_arquivo, "r", encoding="utf-8")
        self._buffer  = [self.EOF_SENTINEL] * (self.HALF_SIZE * 2)
        self._pos     = 0

        self.linha  = 1
        self.coluna = 1

        self._unget_char = None
        self._linha_anterior = 1
        self._coluna_anterior = 1
        self._fechado = False

        self._load_half(0, self.HALF_SIZE)

    @property
    def eof(self) -> bool:
        """Indica se o próximo caractere é o sentinela de EOF."""
        return self.peek() == self.EOF_SENTINEL

    def _load_half(self, start_index: int, end_index: int):
        """Carrega do disco uma metade do buffer."""
        chunk = self._arquivo.read(self.HALF_SIZE - 1)
        metade = "PRIMEIRA" if start_index == 0 else "SEGUNDA"
        print(
            f"[DEBUG Buffer] Carregando chunk do disco na {metade} "
            f"metade do array (Tamanho lido: {len(chunk)} chars)"
        )
        limit = end_index - start_index

        for offset in range(limit):
            self._buffer[start_index + offset] = self.EOF_SENTINEL

        for offset, char in enumerate(chunk):
            self._buffer[start_index + offset] = char

        if len(chunk) == self.HALF_SIZE - 1:
            self._buffer[end_index - 1] = self.EOF_SENTINEL

    def peek(self) -> str:
        """Retorna o próximo caractere sem avançar."""
        if self._unget_char is not None:
            return self._unget_char

        ch = self._buffer[self._pos]
        if ch == self.EOF_SENTINEL:
            if self._pos == self.HALF_SIZE - 1:
                self._load_half(self.HALF_SIZE, self.HALF_SIZE * 2)
                self._pos = self.HALF_SIZE
                ch = self._buffer[self._pos]
            elif self._pos == (self.HALF_SIZE * 2) - 1:
                self._load_half(0, self.HALF_SIZE)
                self._pos = 0
                ch = self._buffer[self._pos]

        return ch

    def advance(self) -> str:
        """Consome um caractere e atualiza linha/coluna."""
        if self._unget_char is not None:
            ch = self._unget_char
            self._unget_char = None
            return ch

        ch = self.peek()
        self._linha_anterior = self.linha
        self._coluna_anterior = self.coluna

        if ch != self.EOF_SENTINEL:
            self._pos += 1
            if ch == "\n":
                self.linha += 1
                self.coluna = 1
            else:
                self.coluna += 1

        return ch

    def unget(self, ch: str):
        """Devolve um caractere ao buffer e restaura linha/coluna."""
        if self._unget_char is not None:
            raise RuntimeError("InputBuffer: tentativa de unget duplo.")
        self._unget_char = ch
        self.linha = self._linha_anterior
        self.coluna = self._coluna_anterior

    def close(self):
        """Fecha o arquivo aberto pelo buffer."""
        if not self._fechado:
            self._arquivo.close()
            self._fechado = True

class Lexer:
    """Reconhece tokens BobEnzo e registra erros léxicos."""

    MAX_ID_LEN = 30

    def __init__(self):
        """Inicializa tabela de símbolos, reservadas e estado da análise."""
        self.symtable = SymbolTable()


        self.reserved_words = {

            "PROGRAM"         : "A01",
            "DECLARATIONS"    : "A02",
            "ENDDECLARACIONS" : "A03",
            "ENDPROGRAM"      : "A04",
            "RETURN"          : "A05",
            "ENDFUNCTION"     : "A06",
            "FUNCTIONS"       : "A07",
            "ENDFUNCTIONS"    : "A08",


            "VARTYPE"         : "A13",
            "FUNCTYPE"        : "A14",
            "PARAMTYPE"       : "A18",
            "VOID"            : "A35",


            "INTEGER"         : "A30",
            "REAL"            : "A20",
            "STRING"          : "A32",
            "CHARACTER"       : "A33",
            "BOOLEAN"         : "A34",


            "IF"              : "A15",
            "ELSE"            : "A16",
            "ENDIF"           : "A17",
            "WHILE"           : "A26",
            "ENDWHILE"        : "A27",
            "BREAK"           : "A28",
            "PRINT"           : "A29",


            "TRUE"            : "A40",
            "FALSE"           : "A41",


            ";"  : "B01",
            ":"  : "B04",
            ","  : "B03",
            "("  : "B05",
            ")"  : "B06",
            "["  : "B08",
            "]"  : "B09",
            "{"  : "B10",
            "}"  : "B11",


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


    def check_reserved(self, lexeme: str) -> str | None:
        """Retorna o código de átomo reservado, quando existir."""
        return self.reserved_words.get(lexeme.upper(), None)

    def _truncate_atom(
        self,
        lexeme: str,
        line: int,
        atom_name: str,
        closing_delimiter: str | None = None,
        ensure_numeric: bool = False,
    ) -> str:
        """Trunca átomos longos e registra o aviso correspondente."""
        if len(lexeme) <= self.MAX_ID_LEN:
            return lexeme

        truncated = lexeme[:self.MAX_ID_LEN]
        if closing_delimiter and lexeme.endswith(closing_delimiter):
            truncated = truncated[: self.MAX_ID_LEN - 1] + closing_delimiter
        if ensure_numeric and truncated.endswith('.'):
            truncated = truncated[:-1]

        self.errors.append(
            f"Aviso na linha {line}: {atom_name} "
            f"'{lexeme}' truncado para '{truncated}' "
            f"({self.MAX_ID_LEN} chars maximos)."
        )
        return truncated

    def _skip(self):
        """Descarta espaços, quebras de linha e comentários."""
        buf = self._buf
        while True:
            ch = buf.peek()

            if ch in (' ', '\t', '\r', '\n'):
                buf.advance()
                continue


            if ch == '/':
                buf.advance()
                if buf.peek() == '/':
                    buf.advance()
                    while True:
                        c = buf.peek()
                        if c in ('\n', InputBuffer.EOF_SENTINEL):
                            break
                        buf.advance()
                    continue
                if buf.peek() == '*':
                    buf.advance()
                    anterior = ''
                    while True:
                        c = buf.advance()
                        if c == InputBuffer.EOF_SENTINEL:
                            break
                        if anterior == '*' and c == '/':
                            break
                        anterior = c
                    continue
                else:

                    buf.unget('/')
                    break

            break

    def next_token(self) -> Token:
        """Reconhece e retorna o próximo token da entrada."""
        buf = self._buf


        self._skip()


        if buf.peek() == InputBuffer.EOF_SENTINEL:
            return Token("EOF", "", buf.linha, buf.coluna)


        linha_tok  = buf.linha
        coluna_tok = buf.coluna
        ch         = buf.peek()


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
                indice_tab = self.symtable.register_identifier(
                    lexeme    = lexema_truncado.upper(),
                    atom_code = "C01",
                    line      = linha_tok,
                    len_before= len_antes,
                    len_after = len_depois,
                )
                tok = Token("C01", lexema_truncado.upper(), linha_tok, coluna_tok, indice_tab)

            self.tokens.append(tok)
            return tok


        if ch.isdigit():
            lexema = []
            while buf.peek().isdigit():
                lexema.append(buf.advance())


            if buf.peek() == '.':
                buf.advance()
                if buf.peek().isdigit():
                    lexema.append('.')
                    while buf.peek().isdigit():
                        lexema.append(buf.advance())
                else:

                    buf.unget('.')

            lexema_truncado = self._truncate_atom(
                "".join(lexema),
                linha_tok,
                "constante numerica",
                ensure_numeric=True,
            )
            tok = Token("C02", lexema_truncado, linha_tok, coluna_tok)
            self.tokens.append(tok)
            return tok


        if ch == '"':
            buf.advance()
            lexema = ['"']
            while True:
                c = buf.peek()
                if c == '"':
                    lexema.append(buf.advance())
                    lexema_truncado = self._truncate_atom(
                        "".join(lexema),
                        linha_tok,
                        "cadeia de caracteres (String)",
                        closing_delimiter='"',
                    )
                    tok = Token("C03", lexema_truncado, linha_tok, coluna_tok)
                    self.tokens.append(tok)
                    return tok
                if c in ('\n', InputBuffer.EOF_SENTINEL):
                    self.errors.append(
                        f"Erro na linha {linha_tok}: "
                        f"cadeia de caracteres (String) nao fechada."
                    )

                    lexema_truncado = self._truncate_atom(
                        "".join(lexema),
                        linha_tok,
                        "cadeia de caracteres (String)",
                        closing_delimiter='"',
                    )
                    return Token("ERRO", lexema_truncado, linha_tok, coluna_tok)
                lexema.append(buf.advance())


        if ch == "'":
            buf.advance()
            lexema = ["'"]
            while True:
                c = buf.peek()
                if c == "'":
                    lexema.append(buf.advance())
                    lexema_truncado = self._truncate_atom(
                        "".join(lexema),
                        linha_tok,
                        "constante de caractere (Char)",
                        closing_delimiter="'",
                    )
                    tok = Token("C04", lexema_truncado, linha_tok, coluna_tok)
                    self.tokens.append(tok)
                    return tok
                if c in ('\n', InputBuffer.EOF_SENTINEL):
                    self.errors.append(
                        f"Erro na linha {linha_tok}: "
                        f"constante de caractere (Char) nao fechada."
                    )
                    lexema_truncado = self._truncate_atom(
                        "".join(lexema),
                        linha_tok,
                        "constante de caractere (Char)",
                        closing_delimiter="'",
                    )
                    return Token("ERRO", lexema_truncado, linha_tok, coluna_tok)
                lexema.append(buf.advance())


        c1 = buf.advance()
        c2 = buf.peek()
        par = c1 + c2


        codigo = self.check_reserved(par)
        if codigo:
            buf.advance()
            tok = Token(codigo, par, linha_tok, coluna_tok)
            self.tokens.append(tok)
            return tok


        codigo = self.check_reserved(c1)
        if codigo:
            tok = Token(codigo, c1, linha_tok, coluna_tok)
            self.tokens.append(tok)
            return tok


        self.errors.append(
            f"Erro na linha {linha_tok}: "
            f"caractere invalido '{c1}' desconsiderado."
        )
        return self.next_token()

    def tokenize(self, caminho_arquivo: str):
        """Varre o arquivo fonte e preenche tokens e erros."""
        self.tokens   = []
        self.errors   = []
        self._buf     = InputBuffer(caminho_arquivo)

        try:
            while True:
                tok = self.next_token()
                if tok.classe == "EOF":
                    break
        finally:
            self._buf.close()

    def generate_lex(self, source_filename: str) -> str:
        """Monta o conteúdo textual do relatório .LEX."""
        sep = "-" * 64
        lines = [
            "Codigo da Equipe: EQ04",
            "",
            "Componentes:",
            "Atila Bezerra Almeida; 0atila.brz0@gmail.com; +55 71 99103-2377",
            "Beatriz Rosa de Almeida; beatriz.almeida@aln.senaicimatec.edu.br; 55 71 98898-8992",
            "Guilherme Gradin Costa; guilherme.c@aln.senaicimatec.edu.br; +55 71 99104-6059",
            "Uriel Henrique Ribeiro Oliveira; uriel.oliveira@ba.estudante.senai.br; +55 71 99184-1382",
            "",
            "RELATORIO DA ANALISE LEXICA.",
            f"Texto fonte analisado: {source_filename}",
            "",
        ]

        for tok in self.tokens:
            indice = tok.indice_tab if tok.indice_tab is not None else "-"
            lines.append(
                f"Lexeme: {tok.lexema}, Codigo: {tok.classe}, "
                f"indiceTabSimb: {indice}, Linha: {tok.linha}."
            )

        if self.errors:
            lines.append("")
            lines.append(sep)
            lines.append(f"  ERROS / AVISOS LEXICOS ({len(self.errors)}):")
            for err in self.errors:
                lines.append(f"    {err}")
            lines.append(sep)

        lines.append("")
        lines.append(f"  Total de tokens reconhecidos : {len(self.tokens)}")
        lines.append(f"  Total de erros lexicos       : {len(self.errors)}")
        lines.append(sep)

        return "\n".join(lines)
