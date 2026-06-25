class TokenOccurrence:
    """Class auxiliar para representar cada ocorrência de um identificador."""
    def __init__(self, lexema, classe, linha, coluna=0):
        self.lexema = lexema
        self.classe = classe
        self.linha = linha
        self.coluna = coluna 


class SymbolTable:
    def __init__(self):
        """
        Inicializa a Tabela de Símbolos.
        Mantém a ordem de inserção dos identificadores distintos e armazena suas ocorrências.
        """
        self._table = {}   # Mapeia lexema -> lista de objetos TokenOccurrence
        self._order = []   # Guarda a ordem estrita em que cada ID inédito apareceu
        self._indices = {} # Mapeia lexema -> índice único (001, 002...) exigido pelo Lexer

    def register_identifier(self, lexeme: str, atom_code: str, line: int, len_before: int, len_after: int) -> int:
        """
        Registra uma ocorrência do identificador. 
        Retorna o índice único associado àquele lexema.
        """
        lexeme_upper = lexeme.upper()

        # Se o identificador é inédito no programa fonte
        if lexeme_upper not in self._table:
            self._table[lexeme_upper] = []
            self._order.append(lexeme_upper)
            self._indices[lexeme_upper] = len(self._order)

        # Adiciona a nova ocorrência à lista correspondente daquele identificador
        nova_ocorrencia = TokenOccurrence(
            lexema=lexeme_upper,
            classe=atom_code,
            linha=line,
            coluna=len_before # Armazenando len_before na coluna conforme regras de compatibilidade anteriores
        )
        self._table[lexeme_upper].append(nova_ocorrencia)

        return self._indices[lexeme_upper]

    def symbols(self):
        """
        Retorna um gerador/iterador de tuplas (lexema, lista_de_ocorrencias)
        seguindo estritamente a ordem de inserção na tabela.
        """
        for lex in self._order:
            yield lex, self._table[lex]

    def generate_tab(self, source_filename: str) -> str:
        """
        Gera o relatório .TAB como string.
        Formato: uma linha por ocorrência de cada identificador.
        """
        sep = "-" * 70
        lines = [
            sep,
            "  Tabela de Simbolos — BobEnzo2026-1            EQ04",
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

        total_reserved = 36 

        lines.append(sep)
        lines.append(f"  Total de identificadores distintos : {len(self._order)}")
        lines.append(f"  Total de ocorrencias registradas   : {entry_num - 1}")
        lines.append(f"  Palavras reservadas da linguagem   : {total_reserved}")
        lines.append(sep)

        return "\n".join(lines)