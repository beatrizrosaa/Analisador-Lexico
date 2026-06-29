"""Tabela de simbolos usada pelo analisador BobEnzo."""


class SymbolEntry:
    """Guarda os dados de um simbolo."""

    MAX_LINES = 5

    def __init__(
        self,
        index: int,
        lexeme: str,
        atom_code: str,
        line: int,
        len_before: int,
        len_after: int,
        symbol_type: str = "-",
    ):
        self.index = index
        self.lexeme = lexeme
        self.atom_code = atom_code
        self.len_before = len_before
        self.len_after = len_after
        self.symbol_type = symbol_type
        self.lines = []
        self.occurrences = 0
        self.add_occurrence(line)

    def add_occurrence(self, line: int):
        """Registra uma ocorrencia e guarda ate cinco linhas."""
        self.occurrences += 1
        if len(self.lines) < self.MAX_LINES:
            self.lines.append(line)


class SymbolTable:
    """Mantem simbolos unicos em ordem de insercao."""

    def __init__(self):
        self._table = {}
        self._order = []
        self._total_occurrences = 0

    def register_symbol(
        self,
        lexeme: str,
        atom_code: str,
        line: int,
        len_before: int,
        len_after: int,
        symbol_type: str = "-",
    ) -> int:
        """Registra um simbolo e retorna seu indice."""
        lex = lexeme.upper()
        code = atom_code.upper()
        key = (code, lex)
        self._total_occurrences += 1

        if key not in self._table:
            index = len(self._order) + 1
            self._order.append(key)
            self._table[key] = SymbolEntry(
                index=index,
                lexeme=lex,
                atom_code=code,
                line=line,
                len_before=len_before,
                len_after=len_after,
                symbol_type=symbol_type.upper() if symbol_type != "-" else "-",
            )
        else:
            entry = self._table[key]
            entry.add_occurrence(line)

        return self._table[key].index

    def register_identifier(self, *args, **kwargs) -> int:
        """Compatibilidade com chamadas antigas."""
        return self.register_symbol(*args, **kwargs)

    def set_symbol_type(self, lexeme: str, symbol_type: str, atom_code: str = "C01"):
        """Mantido por compatibilidade; tipos nao mudam apos a insercao."""
        if len(symbol_type) != 2:
            raise ValueError("Tipo de simbolo deve usar sigla de dois caracteres.")

        key = (atom_code.upper(), lexeme.upper())
        if key not in self._table:
            raise KeyError(f"Simbolo nao encontrado na tabela: {lexeme.upper()}")

    def symbols(self):
        """Itera os simbolos na ordem de insercao."""
        for key in self._order:
            yield self._table[key]

    def generate_tab(self, source_filename: str) -> str:
        """Monta o conteudo textual do relatorio .TAB."""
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
            "RELATORIO DA TABELA DE SIMBOLOS.",
            f"Texto fonte analisado: {source_filename}",
            "",
        ]

        for entry in self.symbols():
            lines.extend(
                [
                    f"Entrada: {entry.index}, Codigo: {entry.atom_code}, Lexeme: {entry.lexeme},",
                    (
                        f"QtdCharsAntesTrunc: {entry.len_before}, "
                        f"QtdCharDepoisTrunc: {entry.len_after},"
                    ),
                    f"TipoSimb: {entry.symbol_type}, Linhas: {tuple(entry.lines)}.",
                    sep,
                    "",
                ]
            )

        if lines[-1] == "":
            lines.pop()

        lines.append(f"Total de identificadores distintos : {len(self._order)}")
        lines.append(f"Total de ocorrencias registradas   : {self._total_occurrences}")
        lines.append("Palavras reservadas da linguagem   : 48")
        lines.append(sep)

        return "\n".join(lines)
