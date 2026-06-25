from symtable import SymbolTable

class Token:
    """Classe leve para encapsular os atributos de cada átomo reconhecido."""
    def __init__(self, classe, lexema, linha, coluna):
        self.classe = classe
        self.lexema = lexema
        self.linha = linha
        self.coluna = coluna


class Lexer:
    def __init__(self):
        self.symtable = SymbolTable()
        
        self.reserved_words = {
            # --- Estrutura Global do Programa ---
            "PROGRAM": "A01",
            "DECLARATIONS": "A02",
            "ENDDECLARACIONS": "A03",
            "FUNCTIONS": "A07",        
            "ENDFUNCTIONS": "A08",
            "ENDPROGRAM": "A04",
            
            # --- Palavras-Chave de Configuração e Tipos ---
            "VARTYPE": "A13",
            "FUNCTYPE": "A14",
            "ENDFUNCTION": "A06",      
            "PARAMTYPE": "A18",
            "VOID": "A35",
            
            # --- Tipos de Dados ---
            "INTEGER": "A30",
            "REAL": "A20",             
            "STRING": "A32",
            "CHARACTER": "A33",
            "BOOLEAN": "A34",
            
            # --- Estruturas de Controlo e Comandos ---
            "IF": "A15",
            "ELSE": "A16",
            "ENDIF": "A17",
            "WHILE": "A26",
            "ENDWHILE": "A27",
            "RETURN": "A07", 
            "BREAK": "A28",
            "PRINT": "A29",
            
            # --- Literais Booleanos ---
            "TRUE": "A40",
            "FALSE": "A41",
            
            # --- Símbolos Fixos e Delimitadores ---
            ";": "B01",
            ":": "B04",                 
            ",": "B03",
            "(": "B05",
            ")": "B06",
            "[": "B08",                 
            "]": "B09",
            "{": "B10",
            "}": "B11",
            
            # --- Operadores de Atribuição, Aritméticos e Relacionais ---
            ":=": "B12",
            "+": "B13",
            "-": "B14",
            "*": "B15",
            "/": "B16",
            "%": "B17",
            "==": "B18",
            "!=": "B19",
            "<": "B20",
            "<=": "B21",
            ">": "B22",
            ">=": "B23",
            "#": "B24"                  
        }

        self.tokens = []
        self.errors = []
        
        # Atributos de estado controlados internamente de forma contínua
        self.posicao = 0
        self.linha = 1
        self.coluna_inicio_linha = 0

    def check_reserved(self, lexeme):
        return self.reserved_words.get(lexeme.upper(), None)

    def next_token(self, codigo_fonte):
        tamanho_fonte = len(codigo_fonte)

        while self.posicao < tamanho_fonte:
            char = codigo_fonte[self.posicao]
            
            # 1. Tratar Espaços em branco e quebras de linha
            if char in [' ', '\t']:       
                self.posicao += 1
                continue
            elif char == '\n':           
                self.linha += 1
                self.posicao += 1
                self.coluna_inicio_linha = self.posicao
                continue
            elif char == '\r':           
                self.posicao += 1
                continue
                
            # 2. Ignorar Comentários de Linha (Começando com //)
            if char == '/' and self.posicao + 1 < tamanho_fonte and codigo_fonte[self.posicao + 1] == '/':
                # Avança o ponteiro até o fim da linha atual (\n)
                while self.posicao < tamanho_fonte and codigo_fonte[self.posicao] != '\n':
                    self.posicao += 1
                continue

            break

        # Se alcançou o fim do arquivo (EOF)
        if self.posicao >= tamanho_fonte:
            return Token("EOF", "", self.linha, self.posicao - self.coluna_inicio_linha + 1)

        coluna = self.posicao - self.coluna_inicio_linha + 1
        char_atual = codigo_fonte[self.posicao]

        # 3. IDENTIFICADORES E PALAVRAS RESERVADAS
        if char_atual.isalpha() or char_atual == '_':
            lexeme_completo = ""
            while self.posicao < tamanho_fonte and (codigo_fonte[self.posicao].isalnum() or codigo_fonte[self.posicao] == '_'):
                lexeme_completo += codigo_fonte[self.posicao]
                self.posicao += 1

            len_after = len(lexeme_completo)
            lexeme_truncado = lexeme_completo[:30]
            len_before = len(lexeme_truncado) 

            atom_code = self.check_reserved(lexeme_truncado)
            
            if atom_code:
                tok = Token(atom_code, lexeme_truncado.upper(), self.linha, coluna)
                self.tokens.append(tok)
                return tok
            else:
                self.symtable.register_identifier(
                    lexeme=lexeme_truncado.upper(),
                    atom_code="C01",
                    line=self.linha,
                    len_before=len_before,
                    len_after=len_after
                )
                tok = Token("C01", lexeme_truncado.upper(), self.linha, coluna)
                self.tokens.append(tok)
                return tok

        # 4. LITERAIS NUMÉRICOS (Inteiros e Reais - C02)
        if char_atual.isdigit():
            lexeme_num = ""
            while self.posicao < tamanho_fonte and codigo_fonte[self.posicao].isdigit():
                lexeme_num += codigo_fonte[self.posicao]
                self.posicao += 1
            
            # Verifica se possui ponto flutuante (ex: 3.14)
            if self.posicao < tamanho_fonte and codigo_fonte[self.posicao] == '.':
                if self.posicao + 1 < tamanho_fonte and codigo_fonte[self.posicao + 1].isdigit():
                    lexeme_num += '.'
                    self.posicao += 1
                    while self.posicao < tamanho_fonte and codigo_fonte[self.posicao].isdigit():
                        lexeme_num += codigo_fonte[self.posicao]
                        self.posicao += 1
            
            tok = Token("C02", lexeme_num, self.linha, coluna)
            self.tokens.append(tok)
            return tok

        # 5. LITERAIS STRING (Constantes de Cadeias - C03)
        if char_atual == '"':
            lexeme_str = '"'
            self.posicao += 1
            while self.posicao < tamanho_fonte and codigo_fonte[self.posicao] != '"' and codigo_fonte[self.posicao] != '\n':
                lexeme_str += codigo_fonte[self.posicao]
                self.posicao += 1
            if self.posicao < tamanho_fonte and codigo_fonte[self.posicao] == '"':
                lexeme_str += '"'
                self.posicao += 1
                tok = Token("C03", lexeme_str, self.linha, coluna)
                self.tokens.append(tok)
                return tok
            else:
                self.errors.append(f"Erro na linha {self.linha}: Cadeia de caracteres constante (String) nao fechada.")
                tok = Token("ERRO", lexeme_str, self.linha, coluna)
                return tok

        # 6. OPERADORES COMPOSTOS (Dois Caracteres)
        # 6. OPERADORES COMPOSTOS (Dois Caracteres)
        if self.posicao + 1 < tamanho_fonte:
            par_caracteres = codigo_fonte[self.posicao:self.posicao+2]
            atom_code_composto = self.check_reserved(par_caracteres)
            if atom_code_composto:
                self.posicao += 2  
                # CORREÇÃO: Alterado 'column=coluna' para 'coluna=coluna'
                tok = Token(atom_code_composto, par_caracteres, self.linha, coluna=coluna)
                self.tokens.append(tok)
                return tok

        # 7. SÍMBOLOS INDIVIDUAIS (Um Caractere)
        atom_code = self.check_reserved(char_atual)
        if atom_code:
            self.posicao += 1
            tok = Token(atom_code, char_atual, self.linha, coluna)
            self.tokens.append(tok)
            return tok
       
        # 8. REGRA DE CORREÇÃO DE ERROS 
        self.errors.append(f"Erro na linha {self.linha}: Caractere inválido '{char_atual}' desconsiderado.")
        self.posicao += 1  
        return self.next_token(codigo_fonte)  
    
    def tokenize(self, codigo_fonte):
        """Varre linearmente o código fonte alimentando a lista interna."""
        self.tokens = []
        self.errors = []
        self.posicao = 0
        self.linha = 1
        self.coluna_inicio_linha = 0
        
        while self.posicao < len(codigo_fonte):
            tok = self.next_token(codigo_fonte)
            if tok.classe == "EOF":
                break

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
            lines.append(f"  ERROS LEXICOS ({len(self.errors)}):")
            for err in self.errors:
                lines.append(f"    {err}")
            lines.append(sep)

        lines.append(f"  Total de tokens reconhecidos : {len(self.tokens)}")
        lines.append(f"  Total de erros lexicos       : {len(self.errors)}")
        lines.append(sep)

        return "\n".join(lines)