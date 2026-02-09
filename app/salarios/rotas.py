from flask import request, render_template, redirect, url_for, flash, send_file
from flask_login import login_required
from . import salario_bp
from .modelos import Salarios
from app.contratos.modelos import Contratos
from app.banco_de_dados import db
from sqlalchemy import extract
from datetime import datetime, date
from app.presencas.modelos import Presencas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from .servicos import calcular_folha_mensal
from openpyxl import Workbook
import os


@salario_bp.route("/contrato/<int:contrato_id>")
@login_required
def listar_salarios(contrato_id):
    contrato=Contratos.query.get_or_404(contrato_id)
    salarios=Salarios.query.filter_by(
        contrato_id=contrato.id,
    ).order_by(Salarios.data_inicio.desc()).all()
    return render_template("salarios/listar.html", contrato=contrato, salarios=salarios)


@salario_bp.route("/criar/<int:contrato_id>", methods=["GET","POST"])
@login_required
def criar_salario(contrato_id):
    contrato=Contratos.query.get_or_404(contrato_id)
    salario_ativo=Salarios.query.filter_by(
        contrato_id=contrato.id,
        ativo=True
    ).first()
    if request.method=="POST":
        valor=float(request.form.get("valor"))
        data_inicio=datetime.strptime(request.form.get("data_inicio"), "%Y-%m-%d").date()
        if salario_ativo:
            salario_ativo.encerrar()
        novo_salario=Salarios(
            contrato_id=contrato.id,
            valor=valor,
            data_inicio=data_inicio
        )
        db.session.add(novo_salario)
        db.session.commit()
        flash("Salario registrado com sucesso.", "sucesso")
        return redirect(url_for("salario.listar_salarios", contrato_id=contrato.id))
    return render_template("salarios/criar_salario.html", contrato=contrato, salario_ativo=salario_ativo)


@salario_bp.route("/contrato/<int:contrato_id>/resumo")
@login_required
def resumo_salario(contrato_id):
    contrato=Contratos.query.get_or_404(contrato_id)
    salario=Salarios.query.filter_by(
        contrato_id=contrato.id,
        ativo=True
    ).first()
    
    if not salario:
        flash("Contrato sem salario ativo.", "erro")
        return redirect(url_for("salario.listar_salarios", contrato_id=contrato.id))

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
        extras=p.horas_extras()
        
        horas_normais+=min(horas, 8)
        horas_extras+=extras
        minutos_atraso=p.minutos_atraso()

    total_pagar=salario.calcular_pagamento(
        horas_normais,
        horas_extras
    )
    return render_template(
        "salarios/resumo.html",
        contrato=contrato,
        salario=salario,
        horas_normais=round(horas_normais, 2),
        horas_extras=round(horas_extras, 2),
        minutos_atraso=minutos_atraso,
        total_pagar=total_pagar
    )

@salario_bp.route("/contrato/<int:contrato_id>/folha-pdf")
@login_required
def gerar_folha_pdf(contrato_id):
    contrato=Contratos.query.get_or_404(contrato_id)
    dados=calcular_folha_mensal(contrato)

    directorio="app/static/arquivos"
    if not os.path.exists(directorio):
        os.makedirs(directorio)

    caminho=os.path.join(directorio,f"folha_{contrato.id}.pdf")
    pdf=SimpleDocTemplate(caminho)
    estilos=getSampleStyleSheet()

    elementos=[]
    elementos.append(Paragraph(f"Folha Salarial-{date.today().strftime('%m/%Y')}", estilos["Title"]))
    elementos.append(Spacer(1,12))
    elementos.append(Paragraph(f"funcionario: {contrato.funcionario.nome_funcionario}", estilos["Normal"]))
    elementos.append(Paragraph(f"Salario base: {dados['salario'].valor}", estilos["Normal"]))
    elementos.append(Spacer(1,12))
    elementos.append(Paragraph(f"Horas normais: {dados['horas_normais']} h", estilos["Normal"]))
    elementos.append(Paragraph(f"Horas extras: {dados['horas_extras']} h", estilos["Normal"]))
    elementos.append(Paragraph(f"Atrasos: {dados['atrasos']} min", estilos["Normal"]))
    elementos.append(Spacer(1,12))
    elementos.append(Paragraph(f"<b>Total a pagar:</b> {dados['total']}", estilos["Heading2"]))
    pdf.build(elementos)
    
    return send_file(caminho, as_attachment=True)

@salario_bp.route("/contrato/<int:contrato_id>/exportar-excel")
@login_required
def exportar_folha_excel(contrato_id):
    contrato=Contratos.query.get_or_404(contrato_id)
    dados=calcular_folha_mensal(contrato)

    if not dados:
        flash("contrato sem salario ativo.", "erro")
        return redirect(url_for("salario.listar_salarios", contrato_id=contrato.id))
    
    wb=Workbook()
    ws=wb.active
    ws.title="Folha Salarial"

    #Cabeçalho
    ws.append(["FOLHA SALARIAL"])
    ws.append([])
    ws.append(["Funcionario", contrato.funcionario.nome_funcionario])
    ws.append(["Contrato", contrato.tipo])
    ws.append(["Mes/Ano", date.today().strftime("%m/%Y")])
    ws.append([])

    #Dados horas
    ws.append(["Horas normais", dados["horas_normais"]])
    ws.append(["Horas extras", dados["horas_extras"]])
    ws.append(["Atrasos (min)", dados["atrasos"]])
    ws.append([])

    #Valores
    ws.append(["Valor por hora", dados["valor_hora"]])
    ws.append(["Total a pagar", dados["total"]])

    # Caminho do ficheiro
    directorio="static/arquivos"
    if not os.path.exists(directorio):
        os.makedirs(directorio)# Cria a pasta caso não exista

    nome_arquivo=f"folha_salarial_{contrato.id}_{date.today().strftime('%m/%Y')}.xlsx"
    caminho=os.path.join(directorio, nome_arquivo)
    wb.save(caminho)

    return send_file(
        caminho, as_attachment=True, download_name=nome_arquivo
    )

