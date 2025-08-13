# app/silvino_routes.py

from flask import Blueprint, render_template, request, flash, redirect, url_for
from .extensions import db
from .models import Usuario, Produto, Assinatura, TicketDPO, MensagemTicket, Incidente
from .decorators import admin_required
from datetime import datetime

silvino_bp = Blueprint('silvino', __name__, url_prefix='/admin')

@silvino_bp.route('/dashboard')
@admin_required
def dashboard():
    total_users = Usuario.query.filter_by(role='cliente').count()
    total_tickets_abertos = TicketDPO.query.filter(TicketDPO.status.in_(['Aberto', 'Em Análise'])).count()
    total_incidentes_recebidos = Incidente.query.filter_by(status='Recebido').count()
    return render_template('silvino/dashboard.html', total_users=total_users, total_tickets_abertos=total_tickets_abertos, total_incidentes_recebidos=total_incidentes_recebidos)

@silvino_bp.route('/users')
@admin_required
def list_users():
    users = Usuario.query.filter_by(role='cliente').order_by(Usuario.id.desc()).all()
    return render_template('silvino/list_users.html', users=users)

@silvino_bp.route('/user/<int:user_id>', methods=['GET', 'POST'])
@admin_required
def edit_user(user_id):
    user = Usuario.query.get_or_404(user_id)
    if request.method == 'POST':
        user.nome_empresa = request.form.get('nome_empresa')
        user.numero_funcionarios = request.form.get('numero_funcionarios')
        user.nicho = request.form.get('nicho')
        user.sub_nicho = request.form.get('sub_nicho')
        db.session.commit()
        flash(f'Dados do usuário {user.email} atualizados.')
        return redirect(url_for('silvino.edit_user', user_id=user.id))
        
    return render_template('silvino/edit_user.html', user=user)

@silvino_bp.route('/tickets')
@admin_required
def list_tickets():
    tickets = TicketDPO.query.order_by(TicketDPO.updated_at.desc()).all()
    return render_template('silvino/list_tickets.html', tickets=tickets)

@silvino_bp.route('/ticket/<int:ticket_id>', methods=['GET', 'POST'])
@admin_required
def view_ticket(ticket_id):
    ticket = TicketDPO.query.get_or_404(ticket_id)
    admin_user = Usuario.query.filter_by(role='admin').first()

    if request.method == 'POST':
        resposta = request.form.get('resposta')
        novo_status = request.form.get('novo_status')
        if resposta:
            nova_mensagem = MensagemTicket(
                ticket_id=ticket.id,
                remetente_id=admin_user.id,
                is_admin_remetente=True,
                conteudo=resposta
            )
            db.session.add(nova_mensagem)
            ticket.status = 'Respondido'
            ticket.updated_at = datetime.utcnow()
            flash('Resposta enviada e status do ticket atualizado para "Respondido".')
        elif novo_status:
            ticket.status = novo_status
            ticket.updated_at = datetime.utcnow()
            flash(f'Status do ticket atualizado para "{novo_status}".')
        
        db.session.commit()
        return redirect(url_for('silvino.view_ticket', ticket_id=ticket.id))

    mensagens = ticket.mensagens.order_by(MensagemTicket.created_at.asc()).all()
    return render_template('silvino/view_ticket.html', ticket=ticket, mensagens=mensagens)

@silvino_bp.route('/incidentes')
@admin_required
def list_incidentes():
    incidentes = Incidente.query.order_by(Incidente.created_at.desc()).all()
    return render_template('silvino/list_incidents.html', incidentes=incidentes)

@silvino_bp.route('/incidente/<int:incidente_id>', methods=['GET', 'POST'])
@admin_required
def view_incidente(incidente_id):
    incidente = Incidente.query.get_or_404(incidente_id)
    if request.method == 'POST':
        novo_status = request.form.get('novo_status')
        if novo_status:
            incidente.status = novo_status
            db.session.commit()
            flash(f'Status do incidente #{incidente.id} atualizado para "{novo_status}".')
        return redirect(url_for('silvino.view_incidente', incidente_id=incidente.id))
        
    return render_template('silvino/view_incidente.html', incidente=incidente)

@silvino_bp.route('/provisionar', methods=['POST'])
@admin_required
def provisionar_usuario():
    email = request.form.get('email')
    product_sku = request.form.get('product_sku')

    if not email or not product_sku:
        flash('E-mail e SKU do produto são obrigatórios.')
        return redirect(url_for('silvino.dashboard'))
    
    user = Usuario.query.filter_by(email=email).first()
    if not user:
        user = Usuario(email=email, role='cliente')
        user.set_password('senha_padrao_123')
        db.session.add(user)
        flash(f'Novo usuário {email} criado com sucesso.')

    produto = Produto.query.filter_by(sku=product_sku).first()
    if not produto:
        # Se o produto não existir no DB (ex: um price_id do Stripe), criamos um registro para ele
        produto = Produto(nome=f"Plano {product_sku}", sku=product_sku, descricao="Criado automaticamente pelo admin")
        db.session.add(produto)
        flash(f'Novo produto/plano {product_sku} foi criado no sistema.')

    # --- LÓGICA DE PROVISIONAMENTO ATUALIZADA ---
    if 'price_' in produto.sku: # Identifica uma assinatura pelo prefixo do Stripe
        if user.assinatura and user.assinatura.status == 'ativa':
            flash(f'Usuário {email} já possui uma assinatura ativa.')
        else:
            # Se já existir uma assinatura (ex: inativa), remove para criar a nova
            assinatura_existente = Assinatura.query.filter_by(usuario_id=user.id).first()
            if assinatura_existente:
                db.session.delete(assinatura_existente)
                db.session.flush()

            # Cria a nova assinatura manual com o plano_id correto
            user.assinatura = Assinatura(
                usuario_id=user.id,
                stripe_subscription_id=f"sub_manual_{datetime.utcnow().timestamp()}",
                plano_id=produto.sku, # Usa o SKU (que é o price_id) como o plano_id
                status='ativa'
            )
            flash(f'Assinatura (manual) do plano "{produto.sku}" ativada para {email}.')
    else: # Lógica para produtos avulsos (como o diagnóstico)
        if user.has_product(produto.sku):
            flash(f'Usuário {email} já possui o produto "{produto.nome}".')
        else:
            user.produtos_comprados.append(produto)
            flash(f'Produto "{produto.nome}" liberado para {email}.')

    db.session.commit()
    
    return redirect(url_for('silvino.list_users'))