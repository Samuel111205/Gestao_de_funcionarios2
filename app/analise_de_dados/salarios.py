import pandas as pd
from app.banco_de_dados import db

def carregar_salarios():
  query="""
    SELECT valor FROM salarios
  """
  df=pd.read_sql(query, db.engine)
  return df


def resumo_salarios():
  df=carregar_salarios()

  total=df["valor"].sum()
  media=df["valor"].mean()
  maior=df["valor"].max()
  menor=df["valor"].min()

  return {
    "custo_total": float(total),
    "media_salarial": float(media),
    "maior_salario": float(maior),
    "menor_salario": float(menor)
  }