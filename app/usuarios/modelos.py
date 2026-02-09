from app.banco_de_dados import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app.auth.tabelas import usuario_permissoes
from datetime import datetime


class Usuarios(UserMixin, db.Model):
    __tablename__ = "usuarios"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, index=True, nullable=False)
    senha = db.Column(db.String(255), nullable=False)  # mantém nome atual para evitar migração automática
    perfil = db.Column(db.String(20), default="usuario", nullable=False)#adimn usuario
    ativo=db.Column(db.Boolean, default=True)
    area=db.Column(db.String(100))# Area do responsavel
    ultima_atualizacao=db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    permissoes = db.relationship(
        "Permissao",
        secondary="usuario_permissoes", #Tabela associativa
        backref=db.backref("usuarios", lazy="dynamic"),
        lazy="dynamic"  # permite consultas sem carregar todas as permissões
    )


    def set_senha(self, senha):
        self.senha = generate_password_hash(senha)

    def verificar_senha(self, senha):
        return check_password_hash(self.senha, senha)

    def is_admin(self):
        return self.tem_permissao("administrador")
    
    def is_resposnavel_da_area(self, area):
        return self.area==area

    def tem_permissao(self, nome_permissao):
        return self.permissoes.filter_by(nome=nome_permissao).first() is not None
    
    def __repr__(self):
        return f"<Usuario id={self.id} nome={self.nome!r} email={self.email!r} perfil={self.perfil!r}>"

