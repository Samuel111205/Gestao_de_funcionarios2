from app.banco_de_dados import db
from datetime import date, datetime, time


class Presencas(db.Model):
    __tablename__ = "presencas"

    id = db.Column(db.Integer, primary_key=True)
    contrato_id=db.Column(db.Integer, db.ForeignKey("contratos.id"), nullable=False)
    data=db.Column(db.Date, nullable=False, default=date.today)
    hora_entrada=db.Column(db.DateTime, nullable=False, default=datetime.now)
    hora_saida=db.Column(db.DateTime)

    status=db.Column(
        db.String(20),
        nullable=False,
        default="presente"
    )#presente| falta| justificativa| ferias
    observacao=db.Column(db.String(255))

    __table_args__=(
        db.UniqueConstraint(
            "contrato_id",
            "data",
            name="unique_presenca_por_dia"
        ),
    )
    JORNADA_DIARIA=8
    TOLERANCIA_MINUTOS=10
    HORA_PADRAO_ENTRADA=time(8,0)

    def registrar_saida(self):
        self.hora_saida=datetime.now()
    
    def horas_trabalhadas(self):
        if self.hora_saida:
            delta=self.hora_saida-self.hora_entrada
            return round(delta.total_seconds()/3600, 2)
        return 0

    def horas_extras(self):
        horas=self.horas_trabalhadas()
        if horas> self.JORNADA_DIARIA:
            return round(horas-self.JORNADA_DIARIA, 2)
        return 0
    
    def minutos_atraso(self):
        hora_padrao=datetime.combine(self.data, self.HORA_PADRAO_ENTRADA)
        atraso=(self.hora_entrada-hora_padrao).total_seconds()/60
        if atraso>self.TOLERANCIA_MINUTOS:
            return int(atraso)

    def __repr__(self):
        return f"<Presenca {self.data} - {self.status}>"
