from app.database import db
from werkzeug.security import generate_password_hash, check_password_hash

class Usuario(db.Model):
    __tablename__ = "usuarios"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    senha = db.Column(db.String(255), nullable=False)
    curso = db.Column(db.String(120), default="UNIFOR")
    semestre = db.Column(db.String(30), default="Ativo")
    telefone = db.Column(db.String(30), default="")
    foto = db.Column(db.String(255), nullable=True)
    verified_student = db.Column(db.Boolean, default=False)

    produtos = db.relationship(
        "Produto",
        backref="usuario",
        lazy=True,
        cascade="all, delete-orphan"
    )

    favoritos = db.relationship(
        "Favorito",
        backref="usuario",
        lazy=True,
        cascade="all, delete-orphan"
    )

    def set_password(self, senha):
        self.senha = generate_password_hash(senha)

    def check_password(self, senha):
        return check_password_hash(self.senha, senha)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.nome,
            "email": self.email,
            "course": self.curso,
            "semester": self.semestre,
            "whatsapp": self.telefone,
            "avatarUrl": self.foto,
            "verifiedStudent": bool(self.verified_student)
        }
