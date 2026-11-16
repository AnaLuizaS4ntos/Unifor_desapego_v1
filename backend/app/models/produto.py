from app.database import db
from datetime import datetime

class Produto(db.Model):
    __tablename__ = "produtos"

    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(150), nullable=False)
    descricao = db.Column(db.Text)
    preco = db.Column(db.Float, default=0.0)
    categoria = db.Column(db.String(80), default="Outros")
    condicao = db.Column(db.String(80), default="Usado - Bom Estado")
    localizacao = db.Column(db.String(80), default="Biblioteca Central")
    imagem = db.Column(db.Text)
    is_doacao = db.Column(db.Boolean, default=False)
    views = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    usuario_id = db.Column(
        db.Integer,
        db.ForeignKey("usuarios.id")
    )

    def to_dict(self):
        vendedor_nome = self.usuario.nome if self.usuario else "Estudante UNIFOR"
        vendedor_curso = self.usuario.curso if self.usuario else "UNIFOR"
        vendedor_semestre = self.usuario.semestre if self.usuario else "Ativo"
        vendedor_telefone = self.usuario.telefone if self.usuario else ""
        vendedor_verificado = self.usuario.verified_student if self.usuario else False
        vendedor_foto = self.usuario.foto if self.usuario else None

        return {
            "id": str(self.id),
            "title": self.titulo,
            "description": self.descricao or "",
            "price": self.preco or 0.0,
            "isDonation": bool(self.is_doacao),
            "category": self.categoria or "Outros",
            "condition": self.condicao or "Usado - Bom Estado",
            "location": self.localizacao or "Campus UNIFOR",
            "images": [self.imagem] if self.imagem else [],
            "seller": {
                "name": vendedor_nome,
                "course": vendedor_curso,
                "semester": vendedor_semestre,
                "whatsapp": vendedor_telefone,
                "avatarUrl": vendedor_foto,
                "verifiedStudent": vendedor_verificado
            },
            "createdAt": self.created_at.strftime("%d/%m/%Y") if self.created_at else "Agora",
            "views": self.views or 0,
            "favoritesCount": len(self.favoritados) if hasattr(self, 'favoritados') else 0,
            "tags": [self.categoria.lower() if self.categoria else "outros"]
        }
