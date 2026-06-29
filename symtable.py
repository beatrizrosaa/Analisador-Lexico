"""
symtable.py - Tabela de Simbolos para o compilador BobEnzo
BobEnzo2026-1 | EQ04

Armazena uma unica entrada para cada identificador (C01), mantendo a ordem
de primeira aparicao e as cinco primeiras linhas onde o simbolo apareceu.
"""


class SymbolEntry:
    """Representa uma entrada unica da tabela de simbolos."""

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
        self.occurrences += 1
        if len(self.lines) < self.MAX_LINES:
            self.lines.append(line)


class SymbolTable:
    """
    Tabela de Simbolos do Static Checker BobEnzo.

    Estrutura interna:
      _table   : dict[lexema -> SymbolEntry] - uma entrada por identificador
      _order   : list[lexema]                - ordem de primeira aparicao
      _indices : dict[lexema -> int]         - indice unico 1-based
    """

    def __init__(self):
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
        """
        Registra a ocorrencia de um identificador e retorna seu indice unico.

        Se o lexema for inedito, cria uma nova entrada. Caso contrario, apenas
        atualiza o total de ocorrencias e a lista das cinco primeiras linhas.
        """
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
        """Atualiza o tipo de um simbolo quando a etapa sintatica definir isso."""
        if len(symbol_type) != 2:
            raise ValueError("Tipo de simbolo deve usar sigla de dois caracteres.")

        lex = lexeme.upper()
        if lex not in self._table:
            raise KeyError(f"Simbolo nao encontrado na tabela: {lex}")

        self._table[lex].symbol_type = symbol_type.upper()

    def symbols(self):
        """Itera entradas na ordem de insercao."""
        for lex in self._order:
            yield self._table[lex]

    def generate_tab(self, source_filename: str) -> str:
        """Gera o relatorio .TAB com uma entrada unica por identificador."""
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
