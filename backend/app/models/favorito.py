from app.database import db
from datetime import datetime

class Favorito(db.Model):
    __tablename__ = "favoritos"

    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)
    produto_id = db.Column(db.Integer, db.ForeignKey("produtos.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    produto = db.relationship("Produto", backref=db.backref("favoritados", lazy="dynamic"))

    __table_args__ = (
        db.UniqueConstraint("usuario_id", "produto_id", name="uq_usuario_produto_favorito"),
    )
