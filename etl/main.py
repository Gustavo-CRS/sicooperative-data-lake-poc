import os
from pyspark.sql import SparkSession
from pyspark.sql.functions import col

def process_data(df_associado, df_conta, df_cartao, df_movimento):
    """
    Processa e une os DataFrames para criar a visão flat do movimento,
    garantindo que todas as colunas sejam do tipo String, conforme requisito.
    """
    df_joined = df_movimento.alias('m') \
        .join(df_cartao.alias('car'), col('m.id_cartao') == col('car.id'), 'inner') \
        .join(df_conta.alias('con'), col('car.id_conta') == col('con.id'), 'inner') \
        .join(df_associado.alias('a'), col('car.id_associado') == col('a.id'), 'inner')

    df_flat = df_joined.select(
        col('a.nome').alias('nome_associado').cast('string'),
        col('a.sobrenome').alias('sobrenome_associado').cast('string'),
        col('a.idade').alias('idade_associado').cast('string'),
        col('m.vlr_transacao').alias('vlr_transacao_movimento').cast('string'),
        col('m.des_transacao').alias('des_transacao_movimento').cast('string'),
        col('m.data_movimento').alias('data_movimento').cast('string'),
        col('car.num_cartao').alias('numero_cartao').cast('string'),
        col('car.nom_impresso').alias('nome_impresso_cartao').cast('string'),
        col('car.data_criacao').alias('data_criacao_cartao').cast('string'),
        col('con.tipo_conta').alias('tipo_conta').cast('string'),
        col('con.data_criacao').alias('data_criacao_conta').cast('string')
    )

    return df_flat

def main():
    spark = SparkSession.builder \
        .appName("SiCooperative Data Lake POC") \
        .config("spark.jars.packages", "org.postgresql:postgresql:42.5.4") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("WARN")

    print("SparkSession iniciada.")

    db_url = os.environ.get('POSTGRES_URL', 'jdbc:postgresql://postgres:5432/sicooperative_db')
    db_user = os.environ.get('POSTGRES_USER', 'sicooperative')
    db_password = os.environ.get('POSTGRES_PASSWORD', 'sicooperativepassword')
    output_dir = os.environ.get('OUTPUT_DIR', '/app/output_data')

    db_properties = {
        "user": db_user,
        "password": db_password,
        "driver": "org.postgresql.Driver"
    }

    try:
        print("Extraindo dados do PostgreSQL...")
        df_associado = spark.read.jdbc(url=db_url, table="associado", properties=db_properties)
        df_conta = spark.read.jdbc(url=db_url, table="conta", properties=db_properties)
        df_cartao = spark.read.jdbc(url=db_url, table="cartao", properties=db_properties)
        df_movimento = spark.read.jdbc(url=db_url, table="movimento", properties=db_properties)

        print("Transformando dados...")
        df_flat = process_data(df_associado, df_conta, df_cartao, df_movimento)
        
        df_flat.show(truncate=False)

        print(f"Escrevendo arquivo CSV no diretório: {output_dir}")
        df_flat.coalesce(1).write \
            .mode("overwrite") \
            .option("header", "true") \
            .csv(output_dir)

        print("Processo ETL concluído com sucesso!")

    except Exception as e:
        print(f"Erro durante o processo ETL: {e}")
    finally:
        spark.stop()

if __name__ == "__main__":
    main()
