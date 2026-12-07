# Portfolio de Analise de Dados

Exemplos pequenos e reproduziveis de analise e qualidade de dados, usando apenas Python e arquivos sinteticos.

> Todos os registros deste repositorio sao ficticios. Nao ha conexoes com APIs, sistemas, marcas ou bases empresariais.

## Exemplos

### Analise de feedback

Carrega respostas sinteticas, valida campos, calcula indicadores por mes e canal e grava um resumo JSON.

```powershell
python examples\feedback\analyze.py --input examples\feedback\data\synthetic_feedback.csv
```

O arquivo de saida vai para `build\feedback_summary.json`, pasta ignorada pelo Git.

### Validacao de CSV

Identifica campos obrigatorios ausentes, datas invalidas, pontuacoes fora do intervalo e identificadores duplicados.

```powershell
python examples\data_quality\check_csv.py examples\data_quality\data\sample.csv
```

O CSV demonstrativo contem erros intencionais; por isso, o comando termina com codigo de saida `1` quando encontra problemas.

## Testes

```powershell
python -m unittest discover -s tests -v
```

## Estrutura

- `examples\feedback\`: metricas de feedback em dados sinteticos.
- `examples\data_quality\`: verificacoes basicas de qualidade de CSV.
- `tests\`: testes automatizados com a biblioteca padrao do Python.

Requer Python 3.10 ou mais recente. Nao ha dependencias externas.

Este repositorio e uma demonstracao tecnica independente. Nao inclua dados pessoais, credenciais, nomes de clientes, caminhos internos ou materiais de terceiros.
