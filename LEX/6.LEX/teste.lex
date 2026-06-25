----------------------------------------------------------------------
  Analisador Lexico — BobEnzo2026-1             EQ04
  Arquivo: teste.261
----------------------------------------------------------------------
  Linha  Coluna  Classe                Lexema
----------------------------------------------------------------------
      3       1  program               program
      3       9  variable              teste
      5       1  declarations          declarations
      6       5  varType               varType
      6      13  integer               integer
      6      21  :                     :
      6      23  variable              valor1
      6      30  ;                     ;
      7       5  varType               varType
      7      13  real                  real
      7      21  :                     :
      7      23  variable              valor2
      7      30  ;                     ;
      8       5  varType               varType
      8      13  boolean               boolean
      8      21  :                     :
      8      23  variable              ativo
      8      29  ;                     ;
      9       1  endDeclaracions       endDeclaracions
     11       1  functions             functions
     12       5  funcType              funcType
     12      14  integer               integer
     12      22  :                     :
     12      24  variable              exemplo
     12      31  (                     (
     12      32  )                     )
     12      34  {                     {
     13       9  variable              var1
     13      14  :=                    :=
     13      17  intConst              10
     13      20  ;                     ;
     14       9  variable              var2
     14      14  :=                    :=
     14      17  realConst             3.14
     14      24  ;                     ;
     15       9  variable              var3
     15      14  :=                    :=
     16       9  variable              var4
     16      14  :=                    :=
     16      20  ;                     ;
     17       9  variable              var5
     17      14  :=                    :=
     17      21  ;                     ;
     18       9  variable              var6
     18      14  :=                    :=
     18      19  ;                     ;
     19       9  return                return
     19      16  variable              var1
     20       5  }                     }
     20       7  endFunction           endFunction
     21       1  endFunctions          endFunctions
     22       1  endProgram            endProgram
----------------------------------------------------------------------
  ERROS LEXICOS (5):
    ERRO LEXICO [14:21] Caractere invalido: '.'
    ERRO LEXICO [15:17] String nao fechada antes do fim da linha
    ERRO LEXICO [16:17] Constante de caractere deve ter exatamente um caractere
    ERRO LEXICO [17:17] Expoente invalido na constante real '12e'
    ERRO LEXICO [18:17] Caractere invalido: '@'
----------------------------------------------------------------------
  Total de tokens reconhecidos : 52
  Total de erros lexicos       : 5
----------------------------------------------------------------------