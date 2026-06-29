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






class Token:
    """Encapsula os atributos de cada átomo reconhecido pelo analisador."""
    def __init__(
        self,
        classe: str,
        lexema: str,
        linha: int,
        coluna: int,
        indice_tab: int | None = None,
    ):
        self.classe     = classe
        self.lexema     = lexema
        self.linha      = linha
        self.coluna     = coluna
        self.indice_tab = indice_tab

    def __repr__(self):
        return (
            f"Token({self.classe!r}, {self.lexema!r}, "
            f"l={self.linha}, c={self.coluna}, tab={self.indice_tab})"
        )






class _StringInputBuffer:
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
    EOF_SENTINEL = "\x00"

    def __init__(self, texto: str):
        self._fonte  = texto
        self._pos    = 0
        self._length = len(texto)


        self.linha            = 1
        self._inicio_linha    = 0


        self._unget_char  = None
        self._unget_linha = 1
        self._unget_init  = 0


    @property
    def coluna(self) -> int:
        """Coluna 1-based do próximo caractere a ser lido."""
        if self._unget_char is not None:

            return self._unget_pos - self._unget_init + 1
        return self._pos - self._inicio_linha + 1

    @property
    def eof(self) -> bool:
        return self._unget_char is None and self._pos >= self._length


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
            self._inicio_linha = self._pos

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

        self._unget_pos   = self._pos - 1






class InputBuffer:
    """
    Buffer de entrada de dupla metade com sentinela.

    Mantem o arquivo aberto e le apenas HALF_SIZE - 1 caracteres por vez,
    alternando entre as duas metades do array interno conforme a varredura
    alcanca o sentinela logico de cada metade.
    """

    HALF_SIZE    = 4096
    EOF_SENTINEL = "\x00"

    def __init__(self, caminho_arquivo: str):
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
        return self.peek() == self.EOF_SENTINEL

    def _load_half(self, start_index: int, end_index: int):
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
        """Retorna o proximo caractere sem avancar o ponteiro."""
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
        """Consome e retorna o proximo caractere; atualiza linha/coluna."""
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
        if not self._fechado:
            self._arquivo.close()
            self._fechado = True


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

    MAX_ID_LEN = 30

    def __init__(self):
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
        """Retorna o código do átomo se o lexeme for reservado, senão None."""
        return self.reserved_words.get(lexeme.upper(), None)

    def _truncate_atom(
        self,
        lexeme: str,
        line: int,
        atom_name: str,
        closing_delimiter: str | None = None,
        ensure_numeric: bool = False,
    ) -> str:
        """Aplica o limite universal de 30 caracteres validos por atomo."""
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
        """
        Filtro de 1º nível (descarte silencioso).

        Consome do InputBuffer todos os caracteres não-significativos:
          - Espaço (0x20) e tabulação (\t)  → descartados
          - Retorno de carro (\r)            → descartado
          - Quebra de linha (\n)             → descartada (InputBuffer
                                               atualiza self._buf.linha)
          - Comentário de linha // … \n      → trecho inteiro descartado
          - Comentário de bloco /* … */      → trecho inteiro descartado

        Ao retornar, o próximo peek() do buffer é sempre um caractere
        significativo ou EOF_SENTINEL.
        """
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
        """Varre o código fonte do início ao fim, preenchendo self.tokens."""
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
