from app.banco_de_dados import db
from datetime import date

class Salarios(db.Model):
    __tablename__="salarios"
    id=db.Column(db.Integer, primary_key=True)
    contrato_id=db.Column(db.Integer, db.ForeignKey("contratos.id"), nullable=False)
    valor=db.Column(db.Float, nullable=False)
    data_inicio=db.Column(db.Date, nullable=False, default=date.today)
    data_fim=db.Column(db.Date)
    ativo=db.Column(db.Boolean, default=True)
    contrato=db.relationship("Contratos", back_populates="salarios", lazy=True)

    HORAS_MENSAIS=176
    ADICIONAR_HORA_EXTRA=1.5 #50%
    def encerrar(self, data_encerramento=None):
        self.ativo=False
        self.data_fim=data_encerramento or date.today()

    def valor_diario(self):
        return self.valor/22
    
    def valor_hora(self):
        return round(self.valor/self.HORAS_MENSAIS, 2)

    def calcular_pagamento(self, horas_normais, horas_extras):
        valor_normal=horas_normais*self.valor_hora()
        valor_extra=horas_extras*self.valor_hora()*self.ADICIONAR_HORA_EXTRA
        return round(valor_normal+valor_extra, 2)

    def __repr__(self):
        status="ativo" if self.ativo else "encerrado"
        return f"<Salario {self.valor} ({status})"
