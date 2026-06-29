"""Analisador lexico da linguagem BobEnzo."""

import re

from symtable import SymbolTable


class Token:
    """Representa um atomo reconhecido pelo lexer."""

    def __init__(
        self,
        classe: str,
        lexema: str,
        linha: int,
        coluna: int,
        indice_tab: int | None = None,
    ):
        self.classe = classe
        self.lexema = lexema
        self.linha = linha
        self.coluna = coluna
        self.indice_tab = indice_tab

    def __repr__(self):
        return (
            f"Token({self.classe!r}, {self.lexema!r}, "
            f"l={self.linha}, c={self.coluna}, tab={self.indice_tab})"
        )


class InputBuffer:
    """Le o arquivo por double buffer e mantem linha/coluna."""

    HALF_SIZE = 4096
    EOF_SENTINEL = "\x00"

    def __init__(self, caminho_arquivo: str):
        self._arquivo = open(caminho_arquivo, "r", encoding="utf-8")
        self._buffer = [self.EOF_SENTINEL] * (self.HALF_SIZE * 2)
        self._pos = 0

        self.linha = 1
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
        limit = end_index - start_index

        for offset in range(limit):
            self._buffer[start_index + offset] = self.EOF_SENTINEL

        for offset, char in enumerate(chunk):
            self._buffer[start_index + offset] = char

        if len(chunk) == self.HALF_SIZE - 1:
            self._buffer[end_index - 1] = self.EOF_SENTINEL

    def peek(self) -> str:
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
    """Reconhece tokens BobEnzo e monta a tabela de simbolos."""

    MAX_ATOM_LEN = 30

    TYPE_WORDS = {"REAL", "INTEGER", "STRING", "BOOLEAN", "CHARACTER", "VOID"}
    TYPE_CODES = {
        "REAL": "FP",
        "INTEGER": "IN",
        "STRING": "ST",
        "CHARACTER": "CH",
        "BOOLEAN": "BL",
        "VOID": "VD",
    }
    ARRAY_TYPE_CODES = {
        "REAL": "AF",
        "INTEGER": "AI",
        "STRING": "AS",
        "CHARACTER": "AC",
        "BOOLEAN": "AB",
    }
    REAL_PATTERN = re.compile(r"^[0-9]+\.[0-9]+(?:E[+-]?[0-9]+)?$")

    def __init__(self):
        self.symtable = SymbolTable()
        self.reserved_words = {
            "BOOLEAN": "A01",
            "BREAK": "A02",
            "CHARACTER": "A03",
            "DECLARATIONS": "A04",
            "ELSE": "A05",
            "ENDDECLARATIONS": "A06",
            "ENDFUNCTION": "A07",
            "ENDFUNCTIONS": "A08",
            "ENDIF": "A09",
            "ENDPROGRAM": "A10",
            "ENDWHILE": "A11",
            "FALSE": "A12",
            "FUNCTIONS": "A13",
            "FUNCTYPE": "A14",
            "IF": "A15",
            "INTEGER": "A16",
            "PARAMTYPE": "A17",
            "PRINT": "A18",
            "PROGRAM": "A19",
            "REAL": "A20",
            "RETURN": "A21",
            "STRING": "A22",
            "TRUE": "A23",
            "VARTYPE": "A24",
            "VOID": "A25",
            "WHILE": "A26",
            ";": "B01",
            ",": "B02",
            ":": "B03",
            ":=": "B04",
            "?": "B05",
            "(": "B06",
            ")": "B07",
            "[": "B08",
            "]": "B09",
            "{": "B10",
            "}": "B11",
            "+": "B12",
            "-": "B13",
            "*": "B14",
            "/": "B15",
            "%": "B16",
            "==": "B17",
            "!=": "B18",
            "#": "B18",
            "<": "B19",
            "<=": "B20",
            ">": "B21",
            ">=": "B22",
        }

        self.tokens: list[Token] = []
        self.errors: list[str] = []
        self._buf: InputBuffer | None = None
        self._expect_program_name = False
        self._func_state: str | None = None
        self._func_type: str | None = None
        self._param_state: str | None = None
        self._param_type: str | None = None
        self._var_state: str | None = None
        self._var_type: str | None = None
        self._var_is_array = False

    def check_reserved(self, lexeme: str) -> str | None:
        return self.reserved_words.get(lexeme.upper())

    def _is_ascii_letter(self, ch: str) -> bool:
        return len(ch) == 1 and ch.isascii() and ("A" <= ch.upper() <= "Z")

    def _is_ascii_digit(self, ch: str) -> bool:
        return len(ch) == 1 and "0" <= ch <= "9"

    def _is_ascii_alnum(self, ch: str) -> bool:
        return self._is_ascii_letter(ch) or self._is_ascii_digit(ch)

    def _is_symbol_start(self, ch: str) -> bool:
        return ch in ";,:?()[]{}+-*/%!=#<>"

    def _is_valid_symbol_ahead(self) -> bool:
        buf = self._buf
        first = buf.peek()
        if first == InputBuffer.EOF_SENTINEL:
            return False

        buf.advance()
        second = buf.peek()
        buf.unget(first)
        return self.check_reserved(first + second) is not None or self.check_reserved(first) is not None

    def _is_atom_boundary(self, ch: str) -> bool:
        return (
            ch == InputBuffer.EOF_SENTINEL
            or ch in " \t\r\n"
            or ch in "\"'"
        )

    def _truncate(self, lexeme: str, closing_delimiter: str | None = None) -> str:
        if len(lexeme) <= self.MAX_ATOM_LEN:
            return lexeme

        if closing_delimiter and lexeme.endswith(closing_delimiter):
            return lexeme[: self.MAX_ATOM_LEN - 1] + closing_delimiter
        return lexeme[: self.MAX_ATOM_LEN]

    def _is_valid_real_lexeme(self, lexeme: str) -> bool:
        return self.REAL_PATTERN.fullmatch(lexeme) is not None

    def _truncate_number(self, lexeme: str, atom_code: str) -> tuple[str, str]:
        truncated = self._truncate(lexeme)
        if atom_code == "C06" or self._is_valid_real_lexeme(truncated):
            return truncated, atom_code

        for end in range(len(truncated) - 1, 0, -1):
            candidate = truncated[:end]
            if self._is_valid_real_lexeme(candidate):
                return candidate, "C07"

        integer_prefix = []
        for ch in lexeme:
            if self._is_ascii_digit(ch):
                integer_prefix.append(ch)
            else:
                break
        return "".join(integer_prefix)[: self.MAX_ATOM_LEN], "C06"

    def _register_symbol(
        self,
        atom_code: str,
        lexeme: str,
        line: int,
        len_before: int,
        len_after: int,
        symbol_type: str = "-",
    ) -> int:
        return self.symtable.register_symbol(
            lexeme=lexeme,
            atom_code=atom_code,
            line=line,
            len_before=len_before,
            len_after=len_after,
            symbol_type=symbol_type,
        )

    def _emit(self, tok: Token) -> Token:
        self.tokens.append(tok)
        self._update_context(tok)
        return tok

    def _skip(self):
        buf = self._buf
        while True:
            ch = buf.peek()

            if ch in (" ", "\t", "\r", "\n"):
                buf.advance()
                continue

            if ch == "/":
                buf.advance()
                if buf.peek() == "/":
                    buf.advance()
                    while buf.peek() not in ("\n", InputBuffer.EOF_SENTINEL):
                        buf.advance()
                    continue
                if buf.peek() == "*":
                    buf.advance()
                    previous = ""
                    while True:
                        c = buf.advance()
                        if c == InputBuffer.EOF_SENTINEL:
                            break
                        if previous == "*" and c == "/":
                            break
                        previous = c
                    continue
                buf.unget("/")
                break

            break

    def _current_identifier_code(self) -> str:
        if self._expect_program_name:
            return "C03"
        if self._func_state == "expect_function_name":
            return "C02"
        return "C01"

    def _current_identifier_type(self, atom_code: str) -> str:
        if atom_code == "C02" and self._func_type:
            return self.TYPE_CODES.get(self._func_type, "-")

        if atom_code == "C01" and self._param_state == "in_param_decl" and self._param_type:
            return self.TYPE_CODES.get(self._param_type, "-")

        if atom_code != "C01" or self._var_state != "in_var_decl" or not self._var_type:
            return "-"
        if self._var_is_array:
            return self.ARRAY_TYPE_CODES.get(self._var_type, "-")
        return self.TYPE_CODES.get(self._var_type, "-")

    def _clear_pending_name_context(self, atom_code: str):
        if atom_code == "C03":
            self._expect_program_name = False
        elif atom_code == "C02":
            self._func_state = None
            self._func_type = None

    def _read_identifier_or_reserved(self, line: int, column: int) -> Token:
        buf = self._buf
        chars = []

        while True:
            c = buf.peek()
            if self._is_atom_boundary(c):
                break
            if self._is_ascii_alnum(c) or c == "_":
                chars.append(buf.advance().upper())
            elif self._is_valid_symbol_ahead():
                break
            else:
                buf.advance()

        full_lexeme = "".join(chars)
        truncated = self._truncate(full_lexeme)
        code = self.check_reserved(truncated)

        if code:
            return self._emit(Token(code, truncated, line, column))

        atom_code = self._current_identifier_code()
        if atom_code in ("C02", "C03") and "_" in full_lexeme:
            self.errors.append(
                f"Erro na linha {line}: {atom_code} invalido; "
                "programName/functionName aceitam apenas letras ASCII e digitos."
            )
            self._clear_pending_name_context(atom_code)
            return Token("ERRO", truncated, line, column)

        symbol_type = self._current_identifier_type(atom_code)
        index = self._register_symbol(
            atom_code=atom_code,
            lexeme=truncated,
            line=line,
            len_before=len(full_lexeme),
            len_after=len(truncated),
            symbol_type=symbol_type,
        )
        return self._emit(Token(atom_code, truncated, line, column, index))

    def _read_digits_skipping_invalid(self) -> str:
        buf = self._buf
        digits = []
        while True:
            c = buf.peek()
            if self._is_ascii_digit(c):
                digits.append(buf.advance())
                continue
            if self._is_atom_boundary(c) or c in ".Ee":
                break
            if self._is_valid_symbol_ahead():
                break
            if self._is_ascii_letter(c):
                break
            buf.advance()
        return "".join(digits)

    def _read_number(self, line: int, column: int) -> Token:
        buf = self._buf
        number = self._read_digits_skipping_invalid()
        atom_code = "C06"

        if buf.peek() == ".":
            buf.advance()
            decimal_digits = self._read_digits_skipping_invalid()
            if decimal_digits:
                number += "." + decimal_digits
                atom_code = "C07"

                if buf.peek() in ("e", "E"):
                    exponent = buf.advance().upper()
                    if buf.peek() in ("+", "-"):
                        exponent += buf.advance()
                    exponent_digits = self._read_digits_skipping_invalid()
                    if not exponent_digits:
                        malformed = number + exponent
                        self.errors.append(
                            f"Erro na linha {line}: expoente de realConst malformado."
                        )
                        return Token("ERRO", self._truncate(malformed), line, column)
                    number += exponent + exponent_digits

        truncated, atom_code = self._truncate_number(number, atom_code)
        return self._emit(Token(atom_code, truncated, line, column))

    def _read_string(self, line: int, column: int) -> Token:
        buf = self._buf
        buf.advance()
        chars = ['"']
        valid = True
        content_len = 0

        while True:
            c = buf.peek()
            if c == '"':
                chars.append(buf.advance())
                break
            if c in ("\n", InputBuffer.EOF_SENTINEL):
                self.errors.append(f"Erro na linha {line}: stringConst nao fechada.")
                lexeme = self._truncate("".join(chars), '"')
                return Token("ERRO", lexeme, line, column)
            consumed = buf.advance()
            if self._is_ascii_alnum(consumed) or consumed in (" ", "$", "_", "."):
                chars.append(consumed.upper())
                content_len += 1
            else:
                valid = False

        full_lexeme = "".join(chars)
        truncated = self._truncate(full_lexeme, '"')
        if not valid or content_len == 0:
            self.errors.append(f"Erro na linha {line}: stringConst invalida.")
            return Token("ERRO", truncated, line, column)

        return self._emit(Token("C04", truncated, line, column))

    def _read_char(self, line: int, column: int) -> Token:
        buf = self._buf
        buf.advance()
        content = []

        while True:
            c = buf.peek()
            if c == "'":
                buf.advance()
                break
            if c in ("\n", InputBuffer.EOF_SENTINEL):
                self.errors.append(f"Erro na linha {line}: charConst nao fechada.")
                lexeme = "'" + "".join(content)
                return Token("ERRO", self._truncate(lexeme, "'"), line, column)
            content.append(buf.advance())

        if len(content) != 1 or not self._is_ascii_letter(content[0]):
            lexeme = "'" + "".join(content).upper() + "'"
            self.errors.append(f"Erro na linha {line}: charConst invalida.")
            return Token("ERRO", self._truncate(lexeme, "'"), line, column)

        lexeme = "'" + content[0].upper() + "'"
        return self._emit(Token("C05", lexeme, line, column))

    def _read_symbol_or_filter(self, line: int, column: int) -> Token:
        buf = self._buf
        first = buf.advance()
        second = buf.peek()
        pair = first + second

        code = self.check_reserved(pair)
        if code:
            buf.advance()
            return self._emit(Token(code, pair, line, column))

        code = self.check_reserved(first)
        if code:
            return self._emit(Token(code, first, line, column))

        return self.next_token()

    def next_token(self) -> Token:
        buf = self._buf
        self._skip()

        if buf.peek() == InputBuffer.EOF_SENTINEL:
            return Token("EOF", "", buf.linha, buf.coluna)

        line = buf.linha
        column = buf.coluna
        ch = buf.peek()

        if self._is_ascii_letter(ch) or ch == "_":
            return self._read_identifier_or_reserved(line, column)
        if self._is_ascii_digit(ch):
            return self._read_number(line, column)
        if ch == '"':
            return self._read_string(line, column)
        if ch == "'":
            return self._read_char(line, column)
        if self._is_symbol_start(ch):
            return self._read_symbol_or_filter(line, column)

        buf.advance()
        return self.next_token()

    def _update_context(self, tok: Token):
        lexeme = tok.lexema.upper()

        if self._expect_program_name:
            if tok.classe == "C03":
                self._expect_program_name = False
        elif lexeme == "PROGRAM":
            self._expect_program_name = True

        if lexeme == "FUNCTYPE":
            self._func_state = "after_functype"
            self._func_type = None
        elif self._func_state == "after_functype":
            if lexeme in self.TYPE_WORDS:
                self._func_type = lexeme
                self._func_state = "after_func_type"
            else:
                self._func_state = None
                self._func_type = None
        elif self._func_state == "after_func_type":
            if lexeme == ":":
                self._func_state = "expect_function_name"
            else:
                self._func_state = None
                self._func_type = None
        elif self._func_state == "expect_function_name" and tok.classe == "C02":
            self._func_state = None

        if lexeme == "PARAMTYPE":
            self._param_state = "after_paramtype"
            self._param_type = None
        elif self._param_state == "after_paramtype":
            if lexeme in self.TYPE_WORDS:
                self._param_type = lexeme
                self._param_state = "after_param_type"
            else:
                self._param_state = None
                self._param_type = None
        elif self._param_state == "after_param_type":
            if lexeme == ":":
                self._param_state = "in_param_decl"
            else:
                self._param_state = None
                self._param_type = None
        elif self._param_state == "in_param_decl":
            if lexeme in (";", ")") or tok.classe.startswith("A"):
                self._param_state = None
                self._param_type = None

        if lexeme == "VARTYPE":
            self._var_state = "after_vartype"
            self._var_type = None
            self._var_is_array = False
        elif self._var_state == "after_vartype":
            if lexeme in self.TYPE_WORDS:
                self._var_type = lexeme
                self._var_state = "after_var_type"
            else:
                self._var_state = None
        elif self._var_state == "after_var_type":
            if lexeme == "[":
                self._var_state = "after_array_open"
            elif lexeme == ":":
                self._var_state = "in_var_decl"
            else:
                self._var_state = None
        elif self._var_state == "after_array_open":
            if lexeme == "]":
                self._var_is_array = True
                self._var_state = "after_var_type"
            else:
                self._var_state = None
        elif self._var_state == "in_var_decl":
            if lexeme == ";" or tok.classe.startswith("A"):
                self._var_state = None
                self._var_type = None
                self._var_is_array = False

    def tokenize(self, caminho_arquivo: str):
        self.tokens = []
        self.errors = []
        self.symtable = SymbolTable()
        self._expect_program_name = False
        self._func_state = None
        self._func_type = None
        self._param_state = None
        self._param_type = None
        self._var_state = None
        self._var_type = None
        self._var_is_array = False
        self._buf = InputBuffer(caminho_arquivo)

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
