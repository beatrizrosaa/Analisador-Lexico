"""
symtable.py — Tabela de Símbolos para o compilador BobEnzo
BobEnzo2026-1 | EQ04

Armazena identificadores (C01) encontrados durante a análise léxica,
mantendo a ordem estrita de primeira aparição e o histórico de ocorrências
(linha de cada uso).
"""


class TokenOccurrence:
    """Representa uma ocorrência individual de um identificador no fonte."""
    def __init__(self, lexema: str, classe: str, linha: int, len_before: int, len_after: int):
        self.lexema     = lexema
        self.classe     = classe
        self.linha      = linha
        self.len_before = len_before   # comprimento original antes da truncagem
        self.len_after  = len_after    # comprimento após truncagem (≤ 30)


class SymbolTable:
    """
    Tabela de Símbolos do Static Checker BobEnzo.

    Estrutura interna:
      _table   : dict[lexema → list[TokenOccurrence]]  – todas as ocorrências
      _order   : list[lexema]                           – ordem de 1ª aparição
      _indices : dict[lexema → int]                     – índice único 1-based
    """

    def __init__(self):
        self._table   = {}
        self._order   = []
        self._indices = {}

    # ── inserção ──────────────────────────────────────────────────────
    def register_identifier(
        self,
        lexeme    : str,
        atom_code : str,
        line      : int,
        len_before: int,
        len_after : int,
    ) -> int:
        """
        Registra uma ocorrência do identificador.

        Se o lexema for inédito, cria nova entrada na tabela.
        Caso contrário, acrescenta apenas a ocorrência (linha de uso).

        Retorna o índice único (1-based) do identificador.
        """
        lex = lexeme.upper()

        if lex not in self._table:
            self._table[lex] = []
            self._order.append(lex)
            self._indices[lex] = len(self._order)

        ocorrencia = TokenOccurrence(
            lexema     = lex,
            classe     = atom_code,
            linha      = line,
            len_before = len_before,
            len_after  = len_after,
        )
        self._table[lex].append(ocorrencia)
        return self._indices[lex]

    # ── iteração ──────────────────────────────────────────────────────
    def symbols(self):
        """Itera (lexema, lista_de_ocorrencias) na ordem de inserção."""
        for lex in self._order:
            yield lex, self._table[lex]

    # ── geração do relatório .TAB ─────────────────────────────────────
    def generate_tab(self, source_filename: str) -> str:
        """Gera o relatório .TAB como string, uma linha por ocorrência."""
        sep = "-" * 70
        lines = [
            sep,
            "  Tabela de Simbolos — BobEnzo2026-1            EQ04",
            f"  Arquivo: {source_filename}",
            sep,
            f"  {'#':>4}  {'Lexema':<20}  {'Classe':<8}  "
            f"{'Linha':>5}  {'AntTrunc':>8}  {'DepTrunc':>8}",
            sep,
        ]

        entry_num = 1
        for lexema, ocorrencias in self.symbols():
            for oc in ocorrencias:
                lines.append(
                    f"  {entry_num:>4}  {oc.lexema:<20}  {oc.classe:<8}  "
                    f"{oc.linha:>5}  {oc.len_before:>8}  {oc.len_after:>8}"
                )
                entry_num += 1

        total_reservados = 36

        lines.append(sep)
        lines.append(f"  Total de identificadores distintos : {len(self._order)}")
        lines.append(f"  Total de ocorrencias registradas   : {entry_num - 1}")
        lines.append(f"  Palavras reservadas da linguagem   : {total_reservados}")
        lines.append(sep)

        return "\n".join(lines)