from flask import Blueprint, jsonify, request
from sqlalchemy import or_, desc, asc, func
from app.database import db
from app.models.produto import Produto
from app.models.usuarios import Usuario
from app.models.favorito import Favorito

products_bp = Blueprint("products", __name__)

# ==================================================
# 1. LISTAR PRODUTOS COM FILTROS E CONTADORES
# ==================================================
@products_bp.route("", methods=["GET"], strict_slashes=False)
def listar_produtos():
    query = Produto.query

    # Filtro de Busca Textual (q)
    q = request.args.get("q", "").strip()
    if q:
        termo = f"%{q}%"
        query = query.filter(
            or_(
                Produto.titulo.ilike(termo),
                Produto.descricao.ilike(termo),
                Produto.categoria.ilike(termo),
                Produto.localizacao.ilike(termo)
            )
        )

    # Filtro de Categoria
    categoria = request.args.get("category", "").strip()
    if categoria and categoria != "Todos":
        if categoria == "Doação":
            query = query.filter(Produto.is_doacao == True)
        else:
            query = query.filter(Produto.categoria == categoria)

    # Filtro de Bloco / Localização
    bloco = request.args.get("bloco", "").strip() or request.args.get("location", "").strip()
    if bloco and bloco != "Todos":
        query = query.filter(Produto.localizacao == bloco)

    # Filtro de Condição / Estado de conservação
    condicao = request.args.get("condition", "").strip()
    if condicao and condicao != "Todos":
        query = query.filter(Produto.condicao == condicao)

    # Filtro de Apenas Favoritos de um Usuário
    user_id = request.args.get("user_id")
    only_favorites = request.args.get("onlyFavorites", "false").lower() == "true"
    if only_favorites and user_id:
        try:
            uid = int(str(user_id).replace("user-", "").strip())
            fav_ids = [f.produto_id for f in Favorito.query.filter_by(usuario_id=uid).all()]
            query = query.filter(Produto.id.in_(fav_ids))
        except ValueError:
            pass

    # Ordenação
    sort_by = request.args.get("sortBy", "recent")
    if sort_by == "price-asc":
        query = query.order_by(asc(Produto.preco), desc(Produto.created_at))
    elif sort_by == "price-desc":
        query = query.order_by(desc(Produto.preco), desc(Produto.created_at))
    elif sort_by == "popular":
        query = query.order_by(desc(Produto.views), desc(Produto.created_at))
    else: # recent
        query = query.order_by(desc(Produto.created_at))

    produtos = query.all()
    lista = [p.to_dict() for p in produtos]

    # Calcular contadores reais de categorias no banco
    todos_produtos = Produto.query.all()
    counts = {
        "Todos": len(todos_produtos),
        "Doação": sum(1 for p in todos_produtos if p.is_doacao),
        "Eletrônicos & Hardware": sum(1 for p in todos_produtos if p.categoria == "Eletrônicos & Hardware"),
        "Livros & Apostilas": sum(1 for p in todos_produtos if p.categoria == "Livros & Apostilas"),
        "Saúde & Jalecos": sum(1 for p in todos_produtos if p.categoria == "Saúde & Jalecos"),
        "Móveis & Kitnet": sum(1 for p in todos_produtos if p.categoria == "Móveis & Kitnet"),
        "Jogos & Lazer": sum(1 for p in todos_produtos if p.categoria == "Jogos & Lazer"),
        "Outros": sum(1 for p in todos_produtos if p.categoria == "Outros"),
    }

    # Se a requisição pedir explicitamente formato estendido com contadores ou lista direta:
    if request.args.get("with_counts") == "true":
        return jsonify({
            "items": lista,
            "categoryCounts": counts
        }), 200

    # Mantém compatibilidade com o frontend atual que espera array direto
    return jsonify(lista), 200


# ==================================================
# 2. CADASTRAR NOVO PRODUTO
# ==================================================
@products_bp.route("", methods=["POST"], strict_slashes=False)
def cadastrar_produto():
    dados = request.get_json() or {}

    imagem_url = None
    if dados.get("images") and isinstance(dados["images"], list) and len(dados["images"]) > 0:
        imagem_url = dados["images"][0]
    elif dados.get("image"):
        imagem_url = dados.get("image")

    # Identificar o usuário que está anunciando
    raw_user_id = dados.get("usuario_id")
    usuario_id_int = None
    if raw_user_id:
        try:
            usuario_id_int = int(str(raw_user_id).replace("user-", "").strip())
        except ValueError:
            pass

    usuario_valido = Usuario.query.get(usuario_id_int) if usuario_id_int else None
    if not usuario_valido:
        # Se não houver usuário logado, pega ou cria um de fallback
        primeiro_usuario = Usuario.query.first()
        if primeiro_usuario:
            usuario_id_int = primeiro_usuario.id
        else:
            user_padrao = Usuario(
                nome=dados.get("seller", {}).get("name") or "Estudante UNIFOR",
                email="estudante@edu.unifor.br",
                curso=dados.get("seller", {}).get("course") or "UNIFOR",
                telefone=dados.get("seller", {}).get("whatsapp") or "85999887766",
                verified_student=True
            )
            user_padrao.set_password("unifor123")
            db.session.add(user_padrao)
            db.session.commit()
            usuario_id_int = user_padrao.id

    is_doacao = bool(dados.get("isDonation") or dados.get("is_doacao", False))
    preco_val = 0.0 if is_doacao else float(dados.get("price", 0.0) or 0.0)

    novo = Produto(
        titulo=dados.get("title", "Sem Título").strip(),
        descricao=dados.get("description", "").strip(),
        preco=preco_val,
        categoria=dados.get("category", "Outros"),
        condicao=dados.get("condition", "Usado - Bom Estado"),
        localizacao=dados.get("location", "Campus UNIFOR"),
        imagem=imagem_url,
        is_doacao=is_doacao,
        views=1,
        usuario_id=usuario_id_int
    )

    db.session.add(novo)
    db.session.commit()

    return jsonify({
        "mensagem": "Produto cadastrado com sucesso.",
        "id": str(novo.id),
        "produto": novo.to_dict()
    }), 201


# ==================================================
# 3. INCREMENTO REAL DE VISUALIZAÇÕES
# ==================================================
@products_bp.route("/<int:id>/view", methods=["POST"], strict_slashes=False)
def incrementar_visualizacao(id):
    produto = Produto.query.get(id)
    if not produto:
        return jsonify({"erro": "Produto não encontrado."}), 404

    produto.views = (produto.views or 0) + 1
    db.session.commit()

    return jsonify({
        "id": str(produto.id),
        "views": produto.views
    }), 200


# ==================================================
# 4. TOGGLE DE FAVORITO NO BANCO DE DADOS
# ==================================================
@products_bp.route("/<int:id>/favorite", methods=["POST"], strict_slashes=False)
def alternar_favorito(id):
    produto = Produto.query.get(id)
    if not produto:
        return jsonify({"erro": "Produto não encontrado."}), 404

    dados = request.get_json() or {}
    raw_user_id = dados.get("usuario_id")
    if not raw_user_id:
        return jsonify({"erro": "É necessário informar usuario_id para favoritar."}), 400

    try:
        user_id = int(str(raw_user_id).replace("user-", "").strip())
    except ValueError:
        return jsonify({"erro": "ID de usuário inválido."}), 400

    fav = Favorito.query.filter_by(usuario_id=user_id, produto_id=id).first()
    if fav:
        db.session.delete(fav)
        db.session.commit()
        is_fav = False
    else:
        novo_fav = Favorito(usuario_id=user_id, produto_id=id)
        db.session.add(novo_fav)
        db.session.commit()
        is_fav = True

    total_favs = Favorito.query.filter_by(produto_id=id).count()
    return jsonify({
        "produto_id": str(id),
        "isFavorite": is_fav,
        "favoritesCount": total_favs
    }), 200


# ==================================================
# 5. REMOVER PRODUTO (CRUD DELETE)
# ==================================================
@products_bp.route("/<int:id>", methods=["DELETE"], strict_slashes=False)
def excluir_produto(id):
    produto = Produto.query.get(id)
    if produto is None:
        return jsonify({"erro": "Produto não encontrado."}), 404

    db.session.delete(produto)
    db.session.commit()

    return jsonify({"mensagem": "Produto removido com sucesso."}), 200
