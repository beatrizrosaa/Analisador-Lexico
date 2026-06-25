# =============================================================================
# symtable.py  —  Tabela de Símbolos  |  Compilador BobEnzo2026-1
# Equipe EQ04 — SENAI Cimatec  |  Compiladores 2026-1
# =============================================================================

# ---------------------------------------------------------------------------
# Palavras reservadas da linguagem BobEnzo2026-1
# Chave: lexema exato  |  Valor: classe do token (igual ao lexema)
# ---------------------------------------------------------------------------
RESERVED_WORDS = {
    # Estrutura do programa
    "program":          "program",
    "declarations":     "declarations",
    "endDeclaracions":  "endDeclaracions",
    "functions":        "functions",
    "endFunctions":     "endFunctions",
    "endProgram":       "endProgram",
    # Declarações
    "varType":          "varType",
    "funcType":         "funcType",
    "paramType":        "paramType",
    "endFunction":      "endFunction",
    # Tipos
    "real":             "real",
    "integer":          "integer",
    "string":           "string",
    "boolean":          "boolean",
    "character":        "character",
    "void":             "void",
    # Comandos de controle
    "if":               "if",
    "endIf":            "endIf",
    "else":             "else",
    "while":            "while",
    "endWhile":         "endWhile",
    "return":           "return",
    "break":            "break",
    "print":            "print",
    # Constantes booleanas
    "true":             "true",
    "false":            "false",
}


# ---------------------------------------------------------------------------
# Token — unidade léxica produzida pelo analisador
# ---------------------------------------------------------------------------
class Token:
    """Representa um token reconhecido pelo analisador léxico."""

    def __init__(self, classe: str, lexema: str, linha: int, coluna: int):
        self.classe = classe    # Classe/categoria do token
        self.lexema = lexema    # Valor literal lido no fonte
        self.linha  = linha     # Linha onde o token começa
        self.coluna = coluna    # Coluna onde o token começa

    def __repr__(self):
        return (f"Token(classe={self.classe!r}, lexema={self.lexema!r}, "
                f"linha={self.linha}, coluna={self.coluna})")


# ---------------------------------------------------------------------------
# SymbolTable — tabela de símbolos (identificadores definidos pelo usuário)
# ---------------------------------------------------------------------------
class SymbolTable:
    """
    Mantém a tabela de símbolos do programa-fonte.
    Registra cada ocorrência de identificador (classe 'variable'),
    permitindo busca por lexema.
    """

    def __init__(self):
        # Dicionário: lexema -> lista de Tokens (uma entrada por ocorrência)
        self._table: dict[str, list[Token]] = {}
        # Ordem de inserção (primeiro aparecimento) para a listagem final
        self._order: list[str] = []

    # ------------------------------------------------------------------ #
    def insert(self, lexema: str, classe: str, linha: int, coluna: int) -> Token:
        """
        Registra uma ocorrência de 'lexema' na tabela.
        Se o lexema ainda não existia, cria a entrada; caso contrário,
        apenas adiciona a nova ocorrência.
        Retorna o Token criado.
        """
        tok = Token(classe, lexema, linha, coluna)
        if lexema not in self._table:
            self._table[lexema] = []
            self._order.append(lexema)
        self._table[lexema].append(tok)
        return tok

    # ------------------------------------------------------------------ #
    def lookup(self, lexema: str) -> list[Token] | None:
        """
        Retorna a lista de ocorrências do lexema, ou None se não existir.
        """
        return self._table.get(lexema)

    # ------------------------------------------------------------------ #
    def symbols(self) -> list[tuple[str, list[Token]]]:
        """
        Retorna todos os símbolos na ordem de primeiro aparecimento:
        lista de (lexema, [Token...]).
        """
        return [(lex, self._table[lex]) for lex in self._order]

    # ------------------------------------------------------------------ #
    def generate_tab(self, source_filename: str) -> str:
        """
        Gera o relatório .TAB como string.
        Formato: uma linha por ocorrência de cada identificador.
        """
        sep = "-" * 70
        lines = [
            sep,
            f"  Tabela de Simbolos — BobEnzo2026-1            EQ04",
            f"  Arquivo: {source_filename}",
            sep,
            f"  {'#':>4}  {'Lexema':<20}  {'Classe':<12}  {'Linha':>5}  {'Coluna':>6}",
            sep,
        ]

        entry_num = 1
        for lexema, ocorrencias in self.symbols():
            for tok in ocorrencias:
                lines.append(
                    f"  {entry_num:>4}  {tok.lexema:<20}  {tok.classe:<12}  "
                    f"{tok.linha:>5}  {tok.coluna:>6}"
                )
                entry_num += 1

        lines.append(sep)
        lines.append(f"  Total de identificadores distintos : {len(self._order)}")
        lines.append(f"  Total de ocorrencias registradas   : {entry_num - 1}")
        lines.append(f"  Palavras reservadas da linguagem   : {len(RESERVED_WORDS)}")
        lines.append(sep)

        return "\n".join(lines)
