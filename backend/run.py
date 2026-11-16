from flask import Flask, jsonify
from flask_cors import CORS
import os
from app.database import db
from app.routes.products import products_bp
from app.routes.auth import auth_bp
from app.models import usuarios, produto, favorito

app = Flask(__name__)

# Configurações do Flask
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB
app.url_map.strict_slashes = False

# Habilita CORS para requisições da Vercel e localhost
CORS(app, resources={r"/*": {"origins": "*"}})

# URL do Banco de Dados PostgreSQL
# Lê a variável DATABASE_URL (injetada no Render ou no .env) ou usa o PostgreSQL local
minha_url_db = os.getenv(
    "DATABASE_URL", 
    "postgresql://postgres:eudeybanana@localhost:5432/unidesapego"
)

# Corrige o prefixo antigo 'postgres://' que o Render costuma enviar para 'postgresql://'
if minha_url_db.startswith("postgres://"):
    minha_url_db = minha_url_db.replace("postgres://", "postgresql://", 1)

app.config["SQLALCHEMY_DATABASE_URI"] = minha_url_db
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

# Registro dos Blueprints
app.register_blueprint(products_bp, url_prefix="/api/products")
app.register_blueprint(auth_bp, url_prefix="/api/auth")

# Health Check para o Render e diagnóstico do Banco
@app.route("/", methods=["GET"])
@app.route("/api/health", methods=["GET"])
def health_check():
    db_status = "conectado"
    try:
        from sqlalchemy import text
        db.session.execute(text("SELECT 1"))
    except Exception as e:
        db_status = f"erro_conexao: {str(e)}"

    return jsonify({
        "status": "online",
        "service": "UniDesapego UNIFOR API (Python/Flask)",
        "database_status": db_status
    }), 200

def seed_initial_data_if_needed():
    """Popula os 8 anúncios de exemplo no PostgreSQL se a tabela estiver zerada"""
    try:
        from app.models.produto import Produto
        from app.models.usuarios import Usuario

        if Produto.query.count() == 0:
            print("🌱 Banco vazio. Criando usuários e anúncios iniciais no PostgreSQL...")
            
            # 1. Usuário padrão para os anúncios
            user = Usuario.query.first()
            if not user:
                user = Usuario(
                    nome="Lucas Ferreira",
                    email="lucas.ferreira@edu.unifor.br",
                    curso="Ciência da Computação",
                    semestre="6º Semestre",
                    telefone="5585988776655",
                    foto="https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=150&q=80",
                    verified_student=True
                )
                user.set_password("unifor2026")
                db.session.add(user)
                db.session.commit()

            # 2. Produtos iniciais do mock
            itens_exemplo = [
                {
                    "titulo": "Kit Arduino Uno R3 + Shield CNC + Módulos Sensores",
                    "descricao": "Kit completo de robótica utilizado na cadeira de Sistemas Embarcados da Ciência da Computação UNIFOR. Acompanha Arduino Uno original, protoboard 830 furos e jumpers.",
                    "preco": 110.0,
                    "is_doacao": False,
                    "categoria": "Eletrônicos & Hardware",
                    "condicao": "Seminovo",
                    "localizacao": "Bloco N (CCT)",
                    "imagem": "https://images.unsplash.com/photo-1553406830-ef2513450d76?auto=format&fit=crop&w=800&q=80",
                    "views": 84
                },
                {
                    "titulo": "Livro Cálculo de James Stewart - Vol. 1 e 2 (7ª Edição)",
                    "descricao": "Livros fundamentais para Cálculo I, II e III no CCT da UNIFOR. Sem grifos de caneta, apenas anotações a lápis.",
                    "preco": 0.0,
                    "is_doacao": True,
                    "categoria": "Livros & Apostilas",
                    "condicao": "Usado - Bom Estado",
                    "localizacao": "Biblioteca Central",
                    "imagem": "https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?auto=format&fit=crop&w=800&q=80",
                    "views": 142
                },
                {
                    "titulo": "Jaleco de Algodão Manga Longa Feminino UNIFOR (Tamanho M)",
                    "descricao": "Jaleco bordado com o brasão de saúde da UNIFOR, 100% algodão gabardine. Usado nos laboratórios do Bloco T.",
                    "preco": 55.0,
                    "is_doacao": False,
                    "categoria": "Saúde & Jalecos",
                    "condicao": "Seminovo",
                    "localizacao": "Bloco T (CCS)",
                    "imagem": "https://images.unsplash.com/photo-1584515979956-d9f6e5d09982?auto=format&fit=crop&w=800&q=80",
                    "views": 65
                },
                {
                    "titulo": "Calculadora Científica Casio FX-991EX ClassWiz",
                    "descricao": "Permitida em provas do CCT. Resolve matrizes, equações do 4º grau e integrais definidas diretamente.",
                    "preco": 130.0,
                    "is_doacao": False,
                    "categoria": "Eletrônicos & Hardware",
                    "condicao": "Seminovo",
                    "localizacao": "Bloco M (CCT)",
                    "imagem": "https://images.unsplash.com/photo-1611125832047-1d7ad1e8e48a?auto=format&fit=crop&w=800&q=80",
                    "views": 110
                },
                {
                    "titulo": "Monitor Dell 24\" IPS Full HD - Ideal para Estudo & Código",
                    "descricao": "Modelo P2419H com ajuste de altura e rotação vertical (modo pivot). Entrada HDMI, DisplayPort e Hub USB.",
                    "preco": 490.0,
                    "is_doacao": False,
                    "categoria": "Eletrônicos & Hardware",
                    "condicao": "Usado - Bom Estado",
                    "localizacao": "Praça de Convivência",
                    "imagem": "https://images.unsplash.com/photo-1527443224154-c4a3942d3acf?auto=format&fit=crop&w=800&q=80",
                    "views": 230
                },
                {
                    "titulo": "Apostilas de Vade Mecum & Doutrina Direito Constitucional (OAB)",
                    "descricao": "Lote de apostilas de revisão e Vade Mecum atualizado. Ideal para alunos do CCJ que vão prestar o exame da ordem.",
                    "preco": 0.0,
                    "is_doacao": True,
                    "categoria": "Livros & Apostilas",
                    "condicao": "Usado - Bom Estado",
                    "localizacao": "Bloco Z (CCJ)",
                    "imagem": "https://images.unsplash.com/photo-1589829545856-d10d557cf95f?auto=format&fit=crop&w=800&q=80",
                    "views": 95
                },
                {
                    "titulo": "Cadeira de Escritório Ergonômica com Apoio Lombar",
                    "descricao": "Cadeira com regulagem de altura a gás e relaxamento. Tecido mesh respirável na cor preta.",
                    "preco": 180.0,
                    "is_doacao": False,
                    "categoria": "Móveis & Kitnet",
                    "condicao": "Usado - Bom Estado",
                    "localizacao": "Centro de Convivência",
                    "imagem": "https://images.unsplash.com/photo-1580481072645-022f9a6d1270?auto=format&fit=crop&w=800&q=80",
                    "views": 178
                },
                {
                    "titulo": "Teclado Mecânico Keychron K2 Wireless Red Switches",
                    "descricao": "Teclado mecânico Bluetooth/USB-C macio e silencioso para usar na biblioteca. Funciona em Mac, Windows e Linux.",
                    "preco": 320.0,
                    "is_doacao": False,
                    "categoria": "Eletrônicos & Hardware",
                    "condicao": "Seminovo",
                    "localizacao": "Bloco N (CCT)",
                    "imagem": "https://images.unsplash.com/photo-1587829741301-dc798b83add3?auto=format&fit=crop&w=800&q=80",
                    "views": 205
                }
            ]

            for item in itens_exemplo:
                p = Produto(
                    titulo=item["titulo"],
                    descricao=item["descricao"],
                    preco=item["preco"],
                    is_doacao=item["is_doacao"],
                    categoria=item["categoria"],
                    condicao=item["condicao"],
                    localizacao=item["localizacao"],
                    imagem=item["imagem"],
                    views=item["views"],
                    usuario_id=user.id
                )
                db.session.add(p)

            db.session.commit()
            print("✅ 8 Anúncios iniciais do campus criados com sucesso no PostgreSQL!")
    except Exception as e:
        print(f"⚠️ Aviso ao verificar dados iniciais: {e}")

with app.app_context():
    try:
        db.create_all()
        print("✅ Tabelas PostgreSQL verificadas/criadas com sucesso!")
        seed_initial_data_if_needed()
    except Exception as e:
        print(f"❌ Erro ao conectar ao PostgreSQL: {e}")

if __name__ == "__main__":
    porta = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=porta, debug=True)
