import pandas as pd
from app.banco_de_dados import db
from datetime import datetime


def contratacoes_por_mes():
  query="""
    SELECT data_admissao FROM funcionarios WHERE data_admissao IS NOT NULL
  """
  df=pd.read_sql(query, db.engine)
  df["data_admissao"]=pd.to_datetime(df["data_admissao"])
  df["mes"]=df["data_admissao"].dt.to_period("M")
  
  resultado=(
    df.groupby("mes").size().reset_index(name="total")
  )
  resultado["mes"]=resultado["mes"].astype(str)

  return resultado.to_dict(orient="records")


def calcular_turnover(ano=None):
  if ano is None:
    ano=datetime.now().year
  
  query="""
    SELECT data_inicio, data_fim
    FROM contratos
  """

  df=pd.read_sql(query, db.engine)
  df["data_inicio"]=pd.to_datetime(df["data_inicio"], errors="coerce")
  df["data_fim"]=pd.to_datetime(df["data_fim"], errors="coerce")

  # Entradas do Ano
  entradas=df[df["data_inicio"].dt.year==ano].shape[0]
  # Saidas do Ano
  saidas=df[df["data_fim"].dt.year==ano].shape[0]

  # Funcionarios medios (aproximação simples)
  total_contratos=df.shape[0]

  if total_contratos ==0:
    taxa_turnover=0
  else:
    taxa_turnover=(saidas/total_contratos)*100
  
  return {
    "ano": ano,
    "entradas": int(entradas),
    "saidas": int(saidas),
    "taxa_turnover_percentual": round(taxa_turnover, 2)
  }


def crescimento_liguido_mensal(ano=None):
  if ano is None:
    ano=datetime.now().year
  
  query="""
    SELECT data_inicio, data_fim
    FROM contratos
  """

  df=pd.read_sql(query, db.engine)
  df["data_inicio"]=pd.to_datetime(df["data_inicio"], errors="coerce")
  df["data_fim"]=pd.to_datetime(df["data_fim"], errors="coerce")

  resultado=[]
  for mes in range(1,13):
    entradas=df[(df["data_inicio"].dt.year==ano) & (df["data_inicio"].dt.month==mes)].shape[0]
    saidas=df[(df["data_fim"].dt.year==ano) & (df["data_fim"].dt.month==mes)].shape[0]
    crescimento=entradas-saidas
    resultado.append({
      "mes": mes,
      "entradas": int(entradas),
      "saidas": int(saidas),
      "crescimento_liguido": int(crescimento)
    })

  return resultado
