import pandas as pd
from app.banco_de_dados import db



def resumo_funcionario():
  query="""
    SELECT f.id, COUNT (c.id) AS contratos_ativos
    FROM funcionarios f LEFT JOIN contratos c ON c.funcionario_id=f.id AND c.ativo=1 GROUP BY f.id
  """

  df=pd.read_sql(query, db.engine)
  total=len(df)
  ativos=len(df[df["contratos_ativos"]>0])
  encerrados=len(df[df[df["contratos_ativos"]==0]])

  return {
    "total_funcionarios": int(total),
    "ativos": int(ativos),
    "encerrados": int(encerrados)
  }