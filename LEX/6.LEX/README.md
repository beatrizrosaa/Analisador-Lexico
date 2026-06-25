# Compilador BobEnzo2026-1 — Etapa 6: LEX
**Equipe EQ04 | SENAI Cimatec | Compiladores 2026-1**

---

## Arquivos entregues

| Arquivo        | Descrição                                      |
|---------------|------------------------------------------------|
| `main.py`     | Ponto de entrada do compilador                 |
| `lexer.py`    | Analisador léxico (`next_token`, `tokenize`)   |
| `symtable.py` | Tabela de símbolos e definição de tokens       |
| `teste.261`   | Programa-exemplo na linguagem BobEnzo2026-1    |

---

## Requisitos

- **Python 3.10 ou superior** (não requer bibliotecas externas)

Verifique sua versão:
```bash
python3 --version
```

---

## Instalação

Nenhuma instalação adicional é necessária. Basta ter Python 3.10+ instalado.

Os três arquivos `.py` devem estar no **mesmo diretório**.

---

## Uso

```bash
python3 main.py <arquivo.261>
```

**Exemplo:**
```bash
python3 main.py teste.261
```

O compilador gera dois arquivos no mesmo diretório do fonte:

| Arquivo gerado   | Conteúdo                                   |
|------------------|--------------------------------------------|
| `<arquivo>.lex`  | Lista de todos os tokens reconhecidos      |
| `<arquivo>.tab`  | Tabela de símbolos (identificadores)       |

---

## Formato dos relatórios

### Relatório `.lex`
```
----------------------------------------------------------------------
  Analisador Lexico — BobEnzo2026-1             EQ04
  Arquivo: teste.261
----------------------------------------------------------------------
  Linha  Coluna  Classe                Lexema
----------------------------------------------------------------------
      4       1  program               program
      4       9  variable              MeuPrograma
      ...
----------------------------------------------------------------------
  Total de tokens reconhecidos : 108
  Total de erros lexicos       : 0
----------------------------------------------------------------------
```

### Relatório `.tab`
```
----------------------------------------------------------------------
  Tabela de Simbolos — BobEnzo2026-1            EQ04
  Arquivo: teste.261
----------------------------------------------------------------------
     #  Lexema                Classe        Linha  Coluna
----------------------------------------------------------------------
     1  MeuPrograma           variable          4       9
     2  contador              variable          6      23
     ...
----------------------------------------------------------------------
  Total de identificadores distintos : 12
  Total de ocorrencias registradas   : 22
  Palavras reservadas da linguagem   : 26
----------------------------------------------------------------------
```

---

## Tokens da linguagem BobEnzo2026-1

### Palavras reservadas (26)
`program` `declarations` `endDeclaracions` `functions` `endFunctions`
`endProgram` `varType` `funcType` `paramType` `endFunction`
`real` `integer` `string` `boolean` `character` `void`
`if` `endIf` `else` `while` `endWhile`
`return` `break` `print` `true` `false`

### Classes de tokens
| Classe        | Padrão                                    | Exemplos                  |
|---------------|-------------------------------------------|---------------------------|
| `variable`    | `[a-zA-Z_][a-zA-Z0-9_]*`                 | `x`, `total`, `calcular`  |
| `intConst`    | `[0-9]+`                                  | `0`, `42`, `100`          |
| `realConst`   | `[0-9]+\.[0-9]+([eE][+-]?[0-9]+)?`       | `3.14`, `1.0e-3`          |
| `stringConst` | `"..."` (aspas duplas)                    | `"hello"`, `"abc"`        |
| `charConst`   | `'.'` (aspas simples, 1 caractere)        | `'a'`, `'Z'`              |

### Operadores
`:=`  `<=`  `<`  `>`  `>=`  `==`  `!=`  `#`  `+`  `-`  `*`  `/`  `%`

### Delimitadores
`(`  `)`  `[`  `]`  `{`  `}`  `;`  `,`  `:`  `?`

### Comentários
Linhas iniciadas por `//` são ignoradas:
```
// Isto é um comentário de linha
```

---

## Tratamento de erros

Erros léxicos **não interrompem** a análise — o analisador registra o erro,
avança um caractere e continua. Ao final, se houver erros, eles são listados
no relatório `.lex` e o programa termina com código de saída `1`.

Exemplos de erros detectados:
- Caractere inválido (ex.: `@`, `$`)
- String não fechada antes do fim da linha
- Constante de caractere com mais de um caractere
- Expoente inválido em constante real (ex.: `1.5e`)

---

## Estrutura dos módulos

```
main.py
 └── compilar()
      ├── lê o arquivo .261
      ├── instancia SymbolTable  (symtable.py)
      ├── instancia Lexer        (lexer.py)
      ├── chama lexer.tokenize()
      ├── grava <arquivo>.lex    via lexer.generate_lex()
      └── grava <arquivo>.tab    via symtable.generate_tab()
```
