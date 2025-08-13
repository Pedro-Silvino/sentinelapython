# app/models.py
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from .extensions import db
from datetime import datetime

# Tabela de associação para mapear quais usuários compraram quais produtos avulsos
usuario_produtos = db.Table('usuario_produtos',
    db.Column('usuario_id', db.Integer, db.ForeignKey('usuario.id'), primary_key=True),
    db.Column('produto_id', db.Integer, db.ForeignKey('produto.id'), primary_key=True)
)

class Usuario(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    hash_senha = db.Column(db.String(128))
    role = db.Column(db.String(20), nullable=False, default='cliente')
    stripe_customer_id = db.Column(db.String(255), nullable=True, unique=True)
    nome_empresa = db.Column(db.String(150), nullable=True)
    numero_funcionarios = db.Column(db.String(50), nullable=True)
    nicho = db.Column(db.String(100), nullable=True)
    sub_nicho = db.Column(db.String(100), nullable=True)
    perfil_completo = db.Column(db.Boolean, default=False, nullable=False)
    viu_tutorial_dashboard = db.Column(db.Boolean, default=False, nullable=False)
    
    diagnosticos = db.relationship('Diagnostico', backref='usuario', lazy='dynamic', cascade="all, delete-orphan")
    solicitacoes = db.relationship('SolicitacaoTitular', backref='empresa_cliente', lazy='dynamic', cascade="all, delete-orphan")
    produtos_comprados = db.relationship('Produto', secondary=usuario_produtos, lazy='subquery', backref=db.backref('compradores', lazy=True))
    assinatura = db.relationship('Assinatura', backref='assinante', uselist=False, cascade="all, delete-orphan")
    tickets_dpo = db.relationship('TicketDPO', backref='autor_ticket', lazy='dynamic', cascade="all, delete-orphan")
    incidentes = db.relationship('Incidente', backref='autor_incidente', lazy='dynamic', cascade="all, delete-orphan")
    anonimizacoes = db.relationship('Anonimizacao', backref='autor_anonimizacao', lazy='dynamic', cascade="all, delete-orphan")


    def set_password(self, password):
        self.hash_senha = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.hash_senha, password)

    def has_product(self, product_sku):
        return any(p.sku == product_sku for p in self.produtos_comprados)

    def has_active_subscription(self):
        return self.assinatura and self.assinatura.status == 'ativa'

class Anonimizacao(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    diagnostico_id = db.Column(db.Integer, db.ForeignKey('diagnostico.id'), nullable=False)
    nome_arquivo_original = db.Column(db.String(255), nullable=False)
    status = db.Column(db.Enum('Pendente', 'Em Processamento', 'Concluído', 'Erro', name='anonimizacao_status_enum'), nullable=False, default='Pendente')
    caminho_arquivo_anonimizado = db.Column(db.String(500), nullable=True)
    caminho_arquivo_mapa = db.Column(db.String(500), nullable=True) # <-- NOVO: Caminho para o mapa de anonimização
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Novo relacionamento para os registros de mapeamento
    registros = db.relationship('AnonimizacaoRegistro', backref='processo', lazy='dynamic', cascade="all, delete-orphan")

# --- NOVO MODELO PARA REGISTROS DE ANONIMIZAÇÃO ---
class AnonimizacaoRegistro(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    anonimizacao_id = db.Column(db.Integer, db.ForeignKey('anonimizacao.id'), nullable=False)
    dado_original = db.Column(db.String(500), nullable=False)
    dado_anonimizado = db.Column(db.String(500), nullable=False)

class Incidente(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    descricao_problema = db.Column(db.Text, nullable=False)
    status = db.Column(db.Enum('Recebido', 'Em Análise', 'Diagnóstico Enviado', name='incidente_status_enum'), nullable=False, default='Recebido')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class TicketDPO(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    titulo = db.Column(db.String(255), nullable=False)
    status = db.Column(db.Enum('Aberto', 'Em Análise', 'Respondido', 'Fechado', name='ticket_status_enum'), nullable=False, default='Aberto')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    mensagens = db.relationship('MensagemTicket', backref='ticket', lazy='dynamic', cascade="all, delete-orphan")

class MensagemTicket(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(db.Integer, db.ForeignKey('ticket_dpo.id'), nullable=False)
    remetente_id = db.Column(db.Integer, nullable=False)
    is_admin_remetente = db.Column(db.Boolean, default=False, nullable=False)
    conteudo = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Produto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    sku = db.Column(db.String(100), unique=True, nullable=False) 
    descricao = db.Column(db.Text)

class Assinatura(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False, unique=True)
    stripe_subscription_id = db.Column(db.String(255), unique=True, nullable=False)
    plano_id = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(50), nullable=False, default='inativa')
    data_inicio = db.Column(db.DateTime, nullable=True)
    data_fim_periodo_atual = db.Column(db.DateTime, nullable=True)
    data_cancelamento = db.Column(db.DateTime, nullable=True)

    def is_active(self):
        return self.status == 'ativa'

class Diagnostico(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    score_de_maturidade = db.Column(db.Float, nullable=False)
    data_conclusao = db.Column(db.DateTime, default=datetime.utcnow)
    json_resultados = db.Column(db.Text, nullable=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    tarefas = db.relationship('TarefaConformidade', backref='diagnostico', lazy='dynamic', cascade="all, delete-orphan")
    anonimizacoes = db.relationship('Anonimizacao', backref='diagnostico', lazy='dynamic', cascade="all, delete-orphan")

class TarefaConformidade(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    descricao = db.Column(db.String(500), nullable=False)
    status = db.Column(db.String(20), nullable=False, default='pendente')
    diagnostico_id = db.Column(db.Integer, db.ForeignKey('diagnostico.id'), nullable=False)
    produto_solucao_link = db.Column(db.String(200), nullable=True)

class SolicitacaoTitular(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    protocolo = db.Column(db.String(20), unique=True, nullable=False)
    email_titular = db.Column(db.String(120), nullable=False)
    tipo_solicitacao = db.Column(db.String(50), nullable=False)
    detalhes = db.Column(db.Text, nullable=True)
    data_recebimento = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), nullable=False, default='aberta')
    cliente_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    logs = db.relationship('SolicitacaoLog', backref='solicitacao', lazy='dynamic', cascade="all, delete-orphan")

class SolicitacaoLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    solicitacao_id = db.Column(db.Integer, db.ForeignKey('solicitacao_titular.id'), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    autor = db.Column(db.String(120)) 
    acao = db.Column(db.Text, nullable=False)