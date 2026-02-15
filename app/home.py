from flask import render_template, Blueprint, request, send_file
from flask_login import login_required
from datetime import date
from sqlalchemy import func
from app.banco_de_dados import db
from app.funcionarios.modelos import Funcionarios, Ferias
from app.contratos.modelos import Contratos
from app.analise_de_dados.salarios import resumo_salarios
from app.analise_de_dados.contratos import contratacoes_por_mes, calcular_turnover
from app.analise_de_dados.evolucao_salarial import salarios_por_mes,custo_por_cargos
from app.analise_de_dados.exportacoes import gerar_relatorio_executivo



home_bp=Blueprint("home",__name__)

@home_bp.route("/")
def conteudo():
    return render_template("conteudo.html")

@home_bp.route("/home")
def home():
    return render_template("home.html")

@home_bp.route("/dashboard")
@login_required
def dashboard():

    ano=date.today().year
    hoje=date.today()
    primeiro_dia_mes=hoje.replace(day=1)

    total_funcionarios=Funcionarios.query.count()
    funcionarios_ativos=Funcionarios.query.join(Contratos).filter(Contratos.ativo==True).distinct().count()
    contratos_ativos = Contratos.query.filter_by(ativo=True).count()
    contratos_encerrados=Contratos.query.filter_by(ativo=False).count()
    contratos_no_mes=Contratos.query.filter(Contratos.data_inicio>=primeiro_dia_mes).count()
    
    """
        custo_salarial_mes=db.session.query(
            func.coalesce(func.sum(Salarios.valor),0)
        ).filter(
            Salarios.ativo==True
        ).scalar()
    """
    dados=resumo_salarios()

    funcionarios_em_ferias_hoje=Ferias.query.filter(
        Ferias.data_inicio<=hoje,
        Ferias.data_fim>=hoje,
        Ferias.ativa==True
    ).count()

    dados_contratos=contratacoes_por_mes()
    dados_salarios=salarios_por_mes()

    return render_template(
        "dashboard.html",
        dados_contratos=dados_contratos,
        dados_salarios=dados_salarios,
        total_funcionarios=total_funcionarios,
        funcionarios_ativos=funcionarios_ativos,
        contratos_ativos=contratos_ativos,
        contratos_encerrados=contratos_encerrados,
        contratos_no_mes=contratos_no_mes,
        salarios=dados,
        funcionarios_em_ferias_hoje=funcionarios_em_ferias_hoje,
        ano=ano
    )


@home_bp.route("/relatorios")
@login_required
def relatorios():

    dados_contratos=contratacoes_por_mes()
    dados_salarios=salarios_por_mes()
    dado_cargos=custo_por_cargos()
    dados_turnover=calcular_turnover()

    return render_template(
        "relatorios.html",
        dados_contratos=dados_contratos,
        dados_salarios=dados_salarios,
        dado_cargos=dado_cargos,
        dados_turnover=dados_turnover
    )


@home_bp.route("/exportar/relatorio-executivo")
def exportar_relatorio_executivo():

    arquivo=gerar_relatorio_executivo()
    
    return send_file(
            arquivo,
            as_attachment=True,
            download_name="relatorio_executivo.xlsx",
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
