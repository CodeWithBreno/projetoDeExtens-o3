# Como Executar o Projeto (Avaliação Acadêmica)

Instruções para rodar o projeto no seu ambiente usando os dados fictícios já incluídos no repositório.

## Pré-requisitos

- Python 3.8 ou superior
- pip (gerenciador de pacotes Python)

## Passo 1: Clonar e instalar dependências

```bash
# Navegue até a pasta do projeto
cd "Projeto de Extensão"

# Instale as dependências
pip install -r requirements.txt
```

## Passo 2: Executar a análise

Os dados já estão em `data/raw/leads_brutos.csv`. Para gerar as análises e visualizações:

### Opção A: Via Jupyter Notebook (recomendado)

```bash
jupyter notebook notebooks/analise_mercado.ipynb
```

No Jupyter: **Cell → Run All** (ou execute célula por célula com Shift+Enter).

### Opção B: Via Jupyter no VS Code

1. Abra a pasta do projeto no VS Code
2. Abra `notebooks/analise_mercado.ipynb`
3. Selecione o kernel Python (canto superior direito)
4. Execute todas as células

## Resultado esperado

Após executar o notebook:

1. **Estatísticas descritivas** no output das células
2. **Gráficos** de distribuição de ratings (Seaborn)
3. **Mapa interativo** exibido no notebook e salvo em `data/mapa_leads.html`
4. Para visualizar o mapa completo: abra `data/mapa_leads.html` em um navegador

## Estrutura dos dados

O arquivo `data/raw/leads_brutos.csv` contém 20 estabelecimentos fictícios com:

| Coluna            | Descrição                    |
|-------------------|------------------------------|
| nome              | Nome do estabelecimento      |
| endereco          | Endereço completo            |
| rating            | Avaliação (1-5)              |
| total_avaliacoes  | Quantidade de avaliações     |
| latitude / longitude | Coordenadas geográficas  |
| keyword_encontrado| Categoria (cafeteria, padaria, etc.) |

## Observação

O script `src/coleta_leads.py` está disponível caso queira reproduzir a coleta (com API ou dados fictícios). Para este exercício de avaliação, **basta executar o notebook** com os dados já fornecidos.
