"""Mineracao de clientes do e-commerce usando K-means.
Requisitos: Python 3.10+, pandas, scikit-learn, SQLAlchemy e psycopg2-binary.
Execute depois de instalar/carregar o Data Warehouse.
"""
import os
import pandas as pd
from sqlalchemy import create_engine, text
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "ecommerce_bd2_entrega2")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")
url = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(url)
consulta = text("""
    SELECT c.cliente_id,
           MAX(c.nome) AS nome_cliente,
           COUNT(DISTINCT f.pedido_id)::integer AS frequencia_pedidos,
           SUM(f.quantidade)::float AS quantidade_itens,
           SUM(f.valor_liquido)::float AS valor_total_gasto,
           (SUM(f.valor_liquido) / NULLIF(COUNT(DISTINCT f.pedido_id), 0))::float AS ticket_medio
    FROM dw_estrela.fato_venda f
    JOIN dw_estrela.dim_cliente c ON c.cliente_sk = f.cliente_sk
    GROUP BY c.cliente_id
    HAVING COUNT(DISTINCT f.pedido_id) > 0
    ORDER BY c.cliente_id
""")
with engine.connect() as conexao:
    dados = pd.read_sql(consulta, conexao)
if len(dados) < 3:
    raise SystemExit("A mineracao precisa de pelo menos 3 clientes com compras validas.")
atributos = ["frequencia_pedidos", "quantidade_itens", "valor_total_gasto", "ticket_medio"]
X = dados[atributos].fillna(0)
escalador = StandardScaler()
X_padronizado = escalador.fit_transform(X)
modelo = KMeans(n_clusters=3, random_state=42, n_init=10)
dados["grupo"] = modelo.fit_predict(X_padronizado)
resumo = dados.groupby("grupo").agg(
    quantidade_clientes=("cliente_id", "count"),
    media_pedidos=("frequencia_pedidos", "mean"),
    media_itens=("quantidade_itens", "mean"),
    media_gasto=("valor_total_gasto", "mean"),
    ticket_medio=("ticket_medio", "mean")
).round(2).sort_values("media_gasto", ascending=False)
nomes = {}
rotulos = ["Alto valor", "Valor intermediario", "Baixo valor"]
for grupo, rotulo in zip(resumo.index, rotulos):
    nomes[grupo] = rotulo
dados["perfil"] = dados["grupo"].map(nomes)
resumo.insert(0, "perfil", [nomes[g] for g in resumo.index])
dados.to_csv("clientes_classificados_kmeans.csv", index=False, encoding="utf-8-sig")
resumo.to_csv("resumo_grupos_kmeans.csv", encoding="utf-8-sig")
print("\nQUANTIDADE DE CLIENTES ANALISADOS:", len(dados))
print("\nRESUMO DOS GRUPOS:")
print(resumo.to_string())
print("\nCENTROIDES PADRONIZADOS (referencia tecnica):")
print(pd.DataFrame(modelo.cluster_centers_, columns=atributos).round(3).to_string())
print("\nArquivos gerados: clientes_classificados_kmeans.csv e resumo_grupos_kmeans.csv")
