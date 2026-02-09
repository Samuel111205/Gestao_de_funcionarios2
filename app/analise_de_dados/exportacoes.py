import pandas as pd
from io import BytesIO
from app.analise_de_dados.evolucao_salarial import custo_por_cargos, salarios_por_mes
from app.analise_de_dados.salarios import resumo_salarios
from app.analise_de_dados.resumo_funcionario import resumo_funcionario



def exportar_cargos_para_excel():
  dados=custo_por_cargos()
  df=pd.DataFrame(dados)
  
  output= BytesIO()

  writer= pd.ExcelWriter(output, engine="openpyxl")
  df.to_excel(writer, index=False, sheet_name="Relatorio_cargos")
  writer.close()
  output.seek(0)

  return output


def gerar_relatorio_executivo():
  output=BytesIO()
   
  #=========== Carregar Dados ===============
  dados_func=resumo_funcionario()
  dados_cargo=custo_por_cargos()
  dados_salario=salarios_por_mes()
  dados_resumo=resumo_salarios()

  df_cargo=pd.DataFrame(dados_cargo)
  df_salario=pd.DataFrame(dados_salario)

  #=========== Criar Resumo ==================

  resumo_data={
    "Indicador": [
      "Total de funcionarios",
      "Funcionarios ativos",
      "Funcionario encerrados",
      "Custo Salarial Total",
      "Media Salarial"
    ],
    "Valor": [
      dados_func["total_funcionarios"],
      dados_func["ativos"],
      dados_func["encerrados"],
      dados_resumo["custo_total"],
      dados_resumo["media_salarial"]
    ]
  }

  df_resumo=pd.DataFrame(resumo_data)

  #============= Criar Excel ===============

  writer=pd.ExcelWriter(output, engine="openpyxl")
  df_resumo.to_excel(writer, index=False, sheet_name="Resumo_Executivo")
  df_cargo.to_excel(writer, index=False, sheet_name="Cargos_e_departamentos")
  df_salario.to_excel(writer, index=False, sheet_name="Salarios")

  writer.close()
  output.seek(0)

  return output

