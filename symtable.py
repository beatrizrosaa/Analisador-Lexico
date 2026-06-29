"""Tabela de símbolos usada pelo analisador BobEnzo."""

class SymbolEntry:
    """Guarda os dados de um identificador."""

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
        """Cria uma entrada da tabela de símbolos."""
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
        """Registra uma ocorrência e guarda até cinco linhas."""
        self.occurrences += 1
        if len(self.lines) < self.MAX_LINES:
            self.lines.append(line)

class SymbolTable:
    """Mantém identificadores únicos em ordem de inserção."""

    def __init__(self):
        """Inicializa as estruturas internas da tabela."""
        self._table = {}
        self._order = []
        self._indices = {}
        self._total_occurrences = 0

    def register_identifier(
        self,
        lexeme: str,
        atom_code: str,
        line: int,
        len_before: int,
        len_after: int,
        symbol_type: str = "-",
    ) -> int:
        """Registra um identificador e retorna seu índice."""
        lex = lexeme.upper()
        self._total_occurrences += 1

        if lex not in self._table:
            index = len(self._order) + 1
            self._order.append(lex)
            self._indices[lex] = index
            self._table[lex] = SymbolEntry(
                index=index,
                lexeme=lex,
                atom_code=atom_code,
                line=line,
                len_before=len_before,
                len_after=len_after,
                symbol_type=symbol_type,
            )
        else:
            self._table[lex].add_occurrence(line)

        return self._indices[lex]

    def set_symbol_type(self, lexeme: str, symbol_type: str):
        """Atualiza o tipo associado a um símbolo."""
        if len(symbol_type) != 2:
            raise ValueError("Tipo de simbolo deve usar sigla de dois caracteres.")

        lex = lexeme.upper()
        if lex not in self._table:
            raise KeyError(f"Simbolo nao encontrado na tabela: {lex}")

        self._table[lex].symbol_type = symbol_type.upper()

    def symbols(self):
        """Itera os símbolos na ordem de inserção."""
        for lex in self._order:
            yield self._table[lex]

    def generate_tab(self, source_filename: str) -> str:
        """Monta o conteúdo textual do relatório .TAB."""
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
        lines.append("Palavras reservadas da linguagem   : 36")
        lines.append(sep)

        return "\n".join(lines)
