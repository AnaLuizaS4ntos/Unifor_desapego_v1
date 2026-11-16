from flask import Blueprint, request, jsonify
from app.database import db
from app.models.usuarios import Usuario

auth_bp = Blueprint("auth", __name__)

def check_unifor_student(email):
    """Verifica se o e-mail pertence ao domínio institucional da UNIFOR"""
    if not email:
        return False
    email_clean = email.strip().lower()
    return email_clean.endswith("@unifor.br") or email_clean.endswith("@edu.unifor.br")

# ==================================================
# 1. CADASTRO DE ESTUDANTE (REGISTER)
# ==================================================
@auth_bp.route("/register", methods=["POST"], strict_slashes=False)
def register():
    dados = request.get_json() or {}

    nome = dados.get("name") or dados.get("nome")
    email = dados.get("email")
    senha = dados.get("password") or dados.get("senha")
    curso = dados.get("course") or dados.get("curso") or "UNIFOR"
    semestre = dados.get("semester") or dados.get("semestre") or "Ativo"
    telefone = dados.get("whatsapp") or dados.get("telefone") or ""

    if not nome or not email or not senha:
        return jsonify({"erro": "Nome, e-mail e senha são obrigatórios."}), 400

    email_clean = email.strip().lower()
    usuario_existente = Usuario.query.filter_by(email=email_clean).first()
    if usuario_existente:
        return jsonify({"erro": "Este e-mail já está cadastrado."}), 400

    is_verified = check_unifor_student(email_clean)
    foto_avatar = dados.get("avatarUrl") or f"https://api.dicebear.com/7.x/bottts/svg?seed={email_clean}"

    novo_usuario = Usuario(
        nome=nome.strip(),
        email=email_clean,
        curso=curso.strip(),
        semestre=semestre.strip(),
        telefone=telefone.strip(),
        foto=foto_avatar,
        verified_student=is_verified
    )
    novo_usuario.set_password(senha)

    db.session.add(novo_usuario)
    db.session.commit()

    return jsonify({
        "mensagem": "Usuário cadastrado com sucesso!",
        "usuario": novo_usuario.to_dict()
    }), 201


# ==================================================
# 2. LOGIN DE USUÁRIO
# ==================================================
@auth_bp.route("/login", methods=["POST"], strict_slashes=False)
def login():
    dados = request.get_json() or {}

    email = dados.get("email")
    senha = dados.get("password") or dados.get("senha")

    if not email or not senha:
        return jsonify({"erro": "Informe e-mail e senha."}), 400

    email_clean = email.strip().lower()
    usuario = Usuario.query.filter_by(email=email_clean).first()

    if usuario is None or not usuario.check_password(senha):
        return jsonify({"erro": "E-mail ou senha incorretos."}), 401

    return jsonify({
        "mensagem": "Login realizado com sucesso!",
        "usuario": usuario.to_dict()
    }), 200


# ==================================================
# 3. PERFIL DO USUÁRIO
# ==================================================
@auth_bp.route("/profile/<int:id>", methods=["GET"], strict_slashes=False)
def perfil(id):
    usuario = Usuario.query.get(id)
    if usuario is None:
        return jsonify({"erro": "Usuário não encontrado."}), 404

    return jsonify({"usuario": usuario.to_dict()}), 200
