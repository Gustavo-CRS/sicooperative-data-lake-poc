import pytest
from pyspark.sql import SparkSession
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    from main import process_data
except ImportError:
    from etl.main import process_data

@pytest.fixture(scope="session")
def spark():
    spark_session = SparkSession.builder \
        .appName("pytest-pyspark") \
        .master("local[2]") \
        .getOrCreate()
    yield spark_session
    spark_session.stop()

def test_process_data(spark):
    data_associado = [(1, 'Joao', 'Silva', 30, 'joao@email.com')]
    df_associado = spark.createDataFrame(data_associado, ['id', 'nome', 'sobrenome', 'idade', 'email'])

    data_conta = [(1, 'Corrente', '2023-01-01 10:00:00', 1)]
    df_conta = spark.createDataFrame(data_conta, ['id', 'tipo_conta', 'data_criacao', 'id_associado'])

    data_cartao = [(1, 1234567890123456, 'JOAO SILVA', '2023-01-02 11:00:00', 1, 1)]
    df_cartao = spark.createDataFrame(data_cartao, ['id', 'num_cartao', 'nom_impresso', 'data_criacao', 'id_conta', 'id_associado'])

    data_movimento = [(1, 150.50, 'Compra', '2023-01-03 12:00:00', 1)]
    df_movimento = spark.createDataFrame(data_movimento, ['id', 'vlr_transacao', 'des_transacao', 'data_movimento', 'id_cartao'])

    df_result = process_data(df_associado, df_conta, df_cartao, df_movimento)
    
    for field in df_result.schema.fields:
        assert field.dataType.typeName() == 'string'

    assert df_result.count() == 1

    row = df_result.collect()[0]
    assert row['nome_associado'] == 'Joao'
    assert row['sobrenome_associado'] == 'Silva'
    assert row['idade_associado'] == '30'
    assert row['vlr_transacao_movimento'] == '150.5'
    assert row['des_transacao_movimento'] == 'Compra'
    assert row['data_movimento'] == '2023-01-03 12:00:00'
    assert row['numero_cartao'] == '1234567890123456'
    assert row['nome_impresso_cartao'] == 'JOAO SILVA'
    assert row['data_criacao_cartao'] == '2023-01-02 11:00:00'
    assert row['tipo_conta'] == 'Corrente'
    assert row['data_criacao_conta'] == '2023-01-01 10:00:00'
