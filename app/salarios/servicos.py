from app.salarios.modelos import Salarios
from app.presencas.modelos import Presencas
from datetime import date
from sqlalchemy import extract

def calcular_folha_mensal(contrato):
  salario=Salarios.query.filter_by(
    contrato_id=contrato.id,
    ativo=True
  ).first()

  hoje=date.today()
  presencas=Presencas.query.filter(
    Presencas.contrato_id==contrato.id,
    Presencas.status=="presente",
    extract("month", Presencas.data)==hoje.month,
    extract("year", Presencas.data)==hoje.year
  ).all()

  horas_normais=0
  horas_extras=0
  minutos_atraso=0

  for p in presencas:
    horas=p.horas_trabalhadas()
    horas_normais+=min(horas, 8)
    horas_extras+=p.horas_extras()
    minutos_atraso+=p.minutos_atraso()
  
  total=salario.calcular_pagamento(
    horas_normais,
    horas_extras
  )

  return {
    "salario": salario,
    "horas_normais": round(horas_normais, 2),
    "horas_extras": round(horas_extras, 2),
    "atrasos": minutos_atraso,
    "valor_hora": salario.valor_hora(),
    "total": round(total, 2)
  }
