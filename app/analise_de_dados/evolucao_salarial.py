import pandas as pd
from app.banco_de_dados import db


def salarios_por_mes():
  query="""
    SELECT s.valor, c.data_inicio
    FROM salarios s JOIN contratos c ON c.id=s.contrato_id
    WHERE c.data_inicio IS NOT NULL
  """

  df=pd.read_sql(query, db.engine)
  df["data_inicio"]=pd.to_datetime(df["data_inicio"])
  df["mes"]=df["data_inicio"].dt.to_period("M")
  resultado=(
    df.groupby("mes")["valor"].sum().reset_index(name="custo_total")
  )

  resultado["mes"]=resultado["mes"].astype(str)

  return resultado.to_dict(orient="records")


def custo_por_cargos():
  query="""
    SELECT d.nome_departamento AS departamento, cg.nome_cargo AS cargo, s.valor
    FROM salarios s JOIN contratos c ON c.id=s.contrato_id
    JOIN funcionarios f ON f.id=c.funcionario_id
    JOIN cargos cg ON cg.id=f.cargo_id
    JOIN departamentos d ON d.id=cg.departamento_id
    WHERE c.data_fim IS NULL
  """

  df=pd.read_sql(query, db.engine)

  resultado=(
    df.groupby(["departamento", "cargo"])["valor"].agg(["sum", "mean", "count"]).reset_index()
  )
  resultado.columns=[
    "departamento",
    "cargo",
    "custo_total",
    "media_salarial",
    "total_contratos"
  ]

  return resultado.to_dict(orient="records")


  