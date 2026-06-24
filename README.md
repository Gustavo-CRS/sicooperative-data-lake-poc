# Desafio Técnico - Engenharia de Dados SiCooperative LTDA

Este projeto é uma Prova de Conceito (POC) de um Data Lake projetado para extrair informações de contas, associados, cartões e movimentações, processar esses dados utilizando processamento distribuído, e gerar uma visão flat única das movimentações em formato CSV.

## Estrutura do Repositório

O projeto foi organizado de forma modular, separando as responsabilidades:
- `/database`: Contém os scripts SQL de inicialização e modelagem do banco de dados relacional.
- `/etl`: Contém o código fonte da aplicação PySpark, Dockerfile para empacotamento e dependências Python (`requirements.txt`).
- `/tests`: Contém os testes unitários da aplicação usando `pytest`.
- `/output_data`: Diretório alvo onde o arquivo CSV processado será gerado.

## Arquitetura e Tecnologias

- **PostgreSQL (15)**: Utilizado para simular o banco de dados transacional de origem onde as tabelas `associado`, `conta`, `cartao` e `movimento` estão hospedadas.
- **Apache Spark (PySpark 3.4.1)**: Framework de processamento distribuído para Big Data escolhido para extrair os dados do PostgreSQL, realizar os joins necessários, transformar os dados (cast para string e formatação do layout) e escrever o arquivo final.
- **Docker e Docker Compose**: Usados para orquestrar e provisionar o ambiente localmente (Banco de Dados + Spark).
- **Pytest**: Utilizado para criar testes unitários garantindo a qualidade do fluxo ETL de forma isolada do banco de dados.

## Decisões de Design e Observações

1. **Adição da coluna `data_criacao` na tabela `cartao`**: Na imagem da modelagem proposta, a tabela `cartao` não continha a coluna `data_criacao`. No entanto, na imagem de saída (`movimento_flat`), foi solicitada a coluna `data_criacao_cartao`. Por esta razão, adicionei a coluna `data_criacao` no momento da criação da tabela `cartao`.
2. **Transformação Flat**: O pipeline converte todas as colunas para o tipo genérico `string` durante o mapeamento (usando `.cast('string')`) para atender estritamente ao layout `movimento_flat` mostrado no desafio.
3. **Escrita em um único arquivo CSV**: Para que os dados processados resultem em um único arquivo flat conforme os requisitos ("escrever e um único arquivo flat"), a função `.coalesce(1)` foi adicionada no fim do script antes da escrita do Dataframe pelo PySpark.
4. **Volume Local (Outputs)**: A pasta de `output_data` gerada no final da execução foi parametrizada utilizando mapeamento de volume no Docker, ou seja, o arquivo CSV aparecerá no diretório raíz do projeto do usuário.

## Como Executar

### Pré-requisitos
- Docker
- Docker Compose

### Passos

1. No terminal do repositório clonado, rode o seguinte comando para construir e inicializar as aplicações:
   ```bash
   docker-compose up --build
   ```
2. **O que acontecerá nos bastidores?**
   - O container `postgres` iniciará primeiro, montando e populando o banco com a pequena massa de dados de teste de forma automática.
   - Após o PostgreSQL ficar *healthy*, o container `spark-etl` executará sua esteira:
     - Primeiro, ele rodará os **testes unitários** (Pytest) validando as regras do código.
     - Em seguida, executará o job principal PySpark. O job se conectará no banco, extrairá as 4 tabelas, aplicará o modelo estrela para achatamento, converterá todas colunas para *String* e despejará o CSV gerado na pasta de saída.
3. Ao término do comando, um novo diretório será criado (se não existir) na sua raiz do projeto, chamado `output_data/`. Lá dentro você encontrará um arquivo `.csv` processado que contém a visão consolidada.

## Testes

Os testes unitários foram feitos em `pytest` que verificam:
- Conversão explícita de Data Types para String.
- Conformidade dos alias (`nome_associado`, `sobrenome_associado`, etc).
- Precisão da junção dos dataframes do escopo de teste.

Para testar localmente (sem ser pelo docker-compose inicial), se houver os requisitos do python ativados (`pip install -r etl/requirements.txt`), execute:
```bash
pytest tests/
```

## O que eu faria com mais tempo?

- **Particionamento**: O processo foi gerado gravando um arquivo inteiro (`coalesce(1)`). Em cenários de Big Data massivo, `coalesce(1)` leva os dados a uma única partição resultando em problemas de memória/performance. Com mais tempo (e dependendo do volume) eu particionaria os dados de saída por `data_movimento` ou escreveria em formatos orientados a colunas e compactos, como `Parquet` ou `Delta Lake`, que são superiores ao CSV para Data Lakes.
- **Orquestração**: Eu adicionaria o **Apache Airflow** na topologia do Docker Compose para engatilhar as tarefas no Spark de tempos em tempos.
- **CI/CD**: Utilização de GitHub Actions para automaticamente buildar a imagem e rodar os testes a cada push ou PR, assim garantindo sempre a estabilidade do repositório.
- **Variáveis / Secret Manager**: Utilização de bibliotecas melhores de gestão das credenciais (`python-dotenv` / AWS Secrets Manager / Azure Key Vault). No momento atual as senhas estão passadas direto no Compose de forma didática.
- **Testes de Carga e Geração de Dados Sintéticos**: Eu criaria um script em Python utilizando bibliotecas como `Faker` para gerar uma massa de dados sintética muito mais robusta e volumosa (milhões de linhas). Isso me permitiria realizar testes reais de estresse no cluster Spark, além de validar de fato as estratégias de particionamento e afinação (tuning) de memória.
