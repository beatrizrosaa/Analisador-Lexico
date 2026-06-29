# Analisador Lexico - BobEnzo2026-1

Static Checker lexico para a linguagem BobEnzo2026-1. O programa le um arquivo-fonte `.261`, gera o relatorio de tokens `.LEX` e a tabela de simbolos `.TAB`.

## Como executar

```bash
python main.py <NomeDoArquivo>
python main.py <NomeDoArquivo>.261
```

A extensao `.261` pode ser omitida. Quando um caminho e informado, os relatorios sao gravados no mesmo caminho base:

```bash
python main.py pasta/Teste
```

gera:

```text
pasta/Teste.LEX
pasta/Teste.TAB
```

## Arquivos

```text
main.py      entrada do programa e geracao dos relatorios
lexer.py     InputBuffer, Token e reconhecimento lexico
symtable.py  tabela de simbolos
```

## Regras implementadas

- A linguagem e case-insensitive; lexemas internos sao normalizados para maiusculas.
- Comentarios `//` e `/* ... */` sao descartados sem gerar token.
- Caracteres invalidos sao filtrados sem gerar erro e sem funcionar como delimitador de atomos.
- Atomos sao truncados para 30 caracteres no token e na tabela, mantendo os tamanhos antes/depois da truncagem.
- `PROGRAM nome` registra `nome` como `C03`.
- `FUNCTYPE tipo : nome` registra `nome` como `C02`.
- Demais identificadores sao `C01`.
- Declaracoes `VARTYPE tipo : x, y` inferem `TipoSimb` quando possivel.
- Declaracoes `VARTYPE tipo [] : v[10]` inferem tipo de vetor quando possivel.
- A tabela registra simbolos `C01` a `C07`, com chave por `(codigo, lexema)`.

## Codigos principais

Palavras reservadas:

```text
BOOLEAN A01  BREAK A02  CHARACTER A03  DECLARATIONS A04
ELSE A05  ENDDECLARATIONS A06  ENDFUNCTION A07  ENDFUNCTIONS A08
ENDIF A09  ENDPROGRAM A10  ENDWHILE A11  FALSE A12
FUNCTIONS A13  FUNCTYPE A14  IF A15  INTEGER A16
PARAMTYPE A17  PRINT A18  PROGRAM A19  REAL A20
RETURN A21  STRING A22  TRUE A23  VARTYPE A24
VOID A25  WHILE A26
```

Simbolos reservados:

```text
; B01    , B02    : B03    := B04   ? B05
( B06    ) B07    [ B08    ] B09    { B10    } B11
+ B12    - B13    * B14    / B15    % B16
== B17   != B18   # B18    < B19    <= B20   > B21   >= B22
```

Identificadores e constantes:

```text
variable C01       functionName C02   programName C03
stringConst C04    charConst C05      intConst C06      realConst C07
```

## Testes manuais obrigatorios

Crie um arquivo `.261` com cada entrada abaixo e execute `python main.py <nome>`.

Teste 1:

```text
var1 var2 var3
var1 var1 var1
var2 var2 var1
; := [ real
```

Esperado: `VAR1`, `VAR2`, `VAR3` como `C01`; `;` como `B01`; `:=` como `B04`; `[` como `B08`; `REAL` como `A20`.

Teste 2:

```text
program meuPrograma
declarations
varType integer: x, y
endDeclarations
endProgram
```

Esperado: `PROGRAM A19`, `MEUPROGRAMA C03`, `VARTYPE A24`, `INTEGER A16`, `X/Y C01` com `TipoSimb IN`.

Teste 3:

```text
funcType integer: soma(?)
return 10
endFunction
```

Esperado: `FUNCTYPE A14`, `INTEGER A16`, `SOMA C02`, `? B05`, `RETURN A21`, `10 C06`, `ENDFUNCTION A07`.

Teste 4:

```text
va@r1
```

Esperado: um unico token `VAR1 C01`, sem erro lexico para `@`.

Teste 5:

```text
123
123.45
123.45e10
123.45e-10
123.45e+10
```

Esperado: `123 C06`; os demais como `C07`.

Teste 6:

```text
"ABC 123 $_."
'A'
```

Esperado: string como `C04`; char como `C05`.

## Formato dos relatorios

`.LEX` lista os tokens na ordem encontrada:

```text
Lexeme: VAR1, Codigo: C01, indiceTabSimb: 1, Linha: 1.
Lexeme: ;, Codigo: B01, indiceTabSimb: -, Linha: 4.
```

`.TAB` lista a situacao final da tabela:

```text
Entrada: 1, Codigo: C01, Lexeme: VAR1,
QtdCharsAntesTrunc: 4, QtdCharDepoisTrunc: 4,
TipoSimb: -, Linhas: (1, 2, 3).
```
