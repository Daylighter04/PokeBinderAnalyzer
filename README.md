# PokéBinder Analyzer

PokéBinder Analyzer é uma aplicação desktop em Python que consome a
[Pokémon TCG API](https://pokemontcg.io/) para buscar cartas do Pokémon
Trading Card Game. O usuário pode adicionar cartas a um binder digital,
salvar a coleção em CSV e visualizar estatísticas e gráficos.

O projeto usa a biblioteca nativa `Tkinter` para a interface e não utiliza
frameworks, interface web ou banco de dados. Os dados
são manipulados com `pandas`, as requisições usam `requests` e os gráficos
são criados com `matplotlib`.

## Funcionalidades

- Busca de cartas pelo nome do Pokémon.
- Interface visual com abas, tabelas, indicadores e barras de progresso.
- Preview com imagem oficial da carta fornecida pela API.
- Carregamento de imagens em segundo plano com cache local em memória.
- Tema escuro permanente em toda a aplicação.
- Autocomplete de nomes usando sugestões da própria API.
- Filtro dos resultados por coleção.
- Rolagem vertical na tela de busca para telas menores.
- Exibição de coleção, raridade, tipos e preço de mercado.
- Inclusão e remoção de cartas no binder.
- Bloqueio de cartas duplicadas pelo ID.
- Persistência automática no arquivo `meu_binder.csv`.
- Estatísticas de quantidade, valor, preço médio e carta mais cara.
- Contagem de cartas por coleção e raridade.
- Gráficos por coleção, raridade e top 10 cartas mais caras.
- Progresso e lista de cartas faltantes de uma coleção.
- Tratamento de falhas de conexão, respostas vazias e cartas sem preço.

## Requisitos

- Python 3.10 ou superior.
- Conexão com a internet para consultar a API.

## Instalação

No terminal, dentro da pasta do projeto:

```bash
python -m pip install -r requirements.txt
```

## Execução

```bash
python main.py
```

Na primeira execução, o arquivo `meu_binder.csv` será criado
automaticamente. Os gráficos serão salvos na pasta `graficos`.

O nome do Pokémon deve ser digitado em inglês. Alguns exemplos:
`charizard`, `pikachu`, `mewtwo`, `eevee`, `gengar`, `lucario` e `snorlax`.

## Chave da API (opcional)

A API funciona sem chave para uso básico. Para limites de requisição maiores,
defina a variável de ambiente `POKEMONTCG_API_KEY` antes de executar:

```powershell
$env:POKEMONTCG_API_KEY="sua-chave"
python main.py
```

## Organização do projeto

```text
PokeBinderAnalyzer/
├── main.py              # ponto de entrada
├── interface.py         # interface gráfica Tkinter
├── api_tcg.py           # comunicação com a API
├── binder.py            # CSV, regras e estatísticas
├── graficos.py          # gráficos Matplotlib
├── imagens.py           # download e cache das imagens
├── config.py            # caminhos e constantes
├── requirements.txt
├── README.md
├── meu_binder.csv       # criado automaticamente
└── graficos/            # criada ao gerar gráficos
```

O CSV usa o seguinte formato:

```text
id,nome,colecao,raridade,tipos,preco_mercado,imagem
```
