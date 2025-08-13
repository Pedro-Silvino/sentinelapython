# app/routes.py

from flask import render_template, redirect, url_for, flash, Blueprint, request, jsonify, session, current_app, send_from_directory
from flask_login import login_user, logout_user, current_user, login_required
from .extensions import db
from .models import (Usuario, Diagnostico, TarefaConformidade, SolicitacaoTitular, 
                     SolicitacaoLog, Produto, Assinatura, TicketDPO, MensagemTicket, 
                     Incidente, Anonimizacao, AnonimizacaoRegistro)
from .diagnosis_logic import LOGO_BASE64, calculate_results, get_all_questions, ADAPTIVE_QUESTIONS
import json
import random
import string
import stripe
from datetime import datetime
import os
from werkzeug.utils import secure_filename
import pandas as pd
import hashlib

bp = Blueprint('main', __name__)

# --- CONFIGURAÇÕES E FUNÇÕES AUXILIARES ---

UPLOAD_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), '..', 'uploads')
ANONIMIZADOS_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), '..', 'anonimizados')

def recalcular_progresso(diagnostico):
    total_tarefas = TarefaConformidade.query.filter_by(diagnostico_id=diagnostico.id).count()
    if total_tarefas == 0: return 100.0
    tarefas_concluidas = TarefaConformidade.query.filter_by(diagnostico_id=diagnostico.id, status='concluida').count()
    return round((tarefas_concluidas / total_tarefas) * 100) if total_tarefas > 0 else 100

def recalcular_score(diagnostico, progresso_percentual):
    score_inicial = diagnostico.score_de_maturidade
    if score_inicial is None: return 0
    score_maximo_ganho = 100 - score_inicial
    score_ganho = (score_maximo_ganho * progresso_percentual) / 100
    return round(score_inicial + score_ganho)

def processar_anonimizacao(filepath, processo_id):
    mapeamento = {}
    colunas_sensíveis = ['nome', 'name', 'cliente', 'client', 'endereço', 'address', 'email', 'e-mail', 'cpf', 'telefone', 'phone']
    
    try:
        if filepath.endswith('.csv'):
            df = pd.read_csv(filepath)
        elif filepath.endswith(('.xls', '.xlsx')):
            df = pd.read_excel(filepath)
        else:
            raise ValueError("Formato de arquivo não suportado")

        df_anonimizado = df.copy()

        for col in df.columns:
            if any(sensivel in col.lower() for sensivel in colunas_sensíveis):
                mapeamento[col] = {}
                valores_unicos = df[col].unique()
                for valor in valores_unicos:
                    if pd.notna(valor):
                        hash_obj = hashlib.sha256(str(valor).encode()).hexdigest()
                        id_anonimo = f"{col.lower()[0]}{hash_obj[:7]}"
                        mapeamento[col][valor] = id_anonimo
                        
                        registro = AnonimizacaoRegistro(
                            anonimizacao_id=processo_id,
                            dado_original=str(valor),
                            dado_anonimizado=id_anonimo
                        )
                        db.session.add(registro)

                df_anonimizado[col] = df_anonimizado[col].map(mapeamento[col]).fillna(df_anonimizado[col])
        
        db.session.commit()
        return df_anonimizado, mapeamento

    except Exception as e:
        print(f"Erro ao processar arquivo: {e}")
        db.session.rollback()
        return None, None

# --- ROTAS DE API ---

@bp.route('/webhook', methods=['POST'])
def webhook():
    stripe.api_key = current_app.config['STRIPE_SECRET_KEY']
    webhook_secret = current_app.config['STRIPE_WEBHOOK_SECRET']
    payload = request.get_data(as_text=True)
    sig_header = request.headers.get('Stripe-Signature')
    try:
        event = stripe.Webhook.construct_event(payload, sig_header, webhook_secret)
    except (ValueError, stripe.error.SignatureVerificationError) as e:
        return 'Invalid payload or signature', 400
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        user = Usuario.query.get(session.get('client_reference_id'))
        if user:
            subscription_details = stripe.Subscription.retrieve(session.get('subscription'))
            plano_id = subscription_details['items']['data'][0]['price']['id']
            nova_assinatura = Assinatura(
                usuario_id=user.id,
                stripe_subscription_id=session.get('subscription'),
                plano_id=plano_id,
                status='ativa',
                data_inicio=datetime.fromtimestamp(subscription_details.current_period_start),
                data_fim_periodo_atual=datetime.fromtimestamp(subscription_details.current_period_end)
            )
            db.session.add(nova_assinatura)
            db.session.commit()
    elif event['type'] in ['customer.subscription.updated', 'customer.subscription.deleted']:
        subscription = event['data']['object']
        assinatura_local = Assinatura.query.filter_by(stripe_subscription_id=subscription.get('id')).first()
        if assinatura_local:
            assinatura_local.status = subscription.get('status')
            assinatura_local.data_fim_periodo_atual = datetime.fromtimestamp(subscription.current_period_end)
            if subscription.get('canceled_at'):
                assinatura_local.data_cancelamento = datetime.fromtimestamp(subscription.canceled_at)
            db.session.commit()
    return 'OK', 200

@bp.route('/api/task/update_status', methods=['POST'])
@login_required
def update_task_status():
    data = request.get_json()
    tarefa = TarefaConformidade.query.get(data.get('task_id'))
    if tarefa and tarefa.diagnostico.usuario_id == current_user.id:
        tarefa.status = 'concluida' if data.get('is_checked') else 'pendente'
        db.session.commit()
        
        novo_progresso = recalcular_progresso(tarefa.diagnostico)
        novo_score = recalcular_score(tarefa.diagnostico, novo_progresso)
        
        return jsonify({'status': 'sucesso', 'novo_progresso': novo_progresso, 'novo_score': novo_score})
    return jsonify({'status': 'erro'}), 404

@bp.route('/api/anonimizador/upload', methods=['POST'])
@login_required
def upload_anonimizador():
    if not current_user.has_active_subscription():
        return jsonify({'status': 'erro', 'mensagem': 'Acesso negado.'}), 403

    if 'file' not in request.files: return jsonify({'status': 'erro', 'mensagem': 'Nenhum arquivo enviado.'}), 400
    file = request.files['file']
    if file.filename == '': return jsonify({'status': 'erro', 'mensagem': 'Nenhum arquivo selecionado.'}), 400

    diagnostico_atual = Diagnostico.query.filter_by(usuario_id=current_user.id).order_by(Diagnostico.data_conclusao.desc()).first()
    if not diagnostico_atual:
        return jsonify({'status': 'erro', 'mensagem': 'Nenhum diagnóstico encontrado para associar o arquivo.'}), 400

    if file:
        filename = secure_filename(file.filename)
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)
        timestamp = int(datetime.now().timestamp())
        filepath = os.path.join(UPLOAD_FOLDER, f"{current_user.id}_{timestamp}_{filename}")
        file.save(filepath)

        nova_anonimizacao = Anonimizacao(
            usuario_id=current_user.id,
            diagnostico_id=diagnostico_atual.id,
            nome_arquivo_original=filename,
            status='Em Processamento'
        )
        db.session.add(nova_anonimizacao)
        db.session.commit()

        df_anonimizado, mapa = processar_anonimizacao(filepath, nova_anonimizacao.id)

        if df_anonimizado is not None:
            os.makedirs(ANONIMIZADOS_FOLDER, exist_ok=True)
            base_filename = f"{nova_anonimizacao.id}_{os.path.splitext(filename)[0]}"
            
            path_resultado = os.path.join(ANONIMIZADOS_FOLDER, f"{base_filename}_anonimizado.csv")
            path_mapa = os.path.join(ANONIMIZADOS_FOLDER, f"{base_filename}_mapa.json")

            df_anonimizado.to_csv(path_resultado, index=False, encoding='utf-8-sig')
            with open(path_mapa, 'w', encoding='utf-8') as f:
                json.dump(mapa, f, indent=4, ensure_ascii=False)
            
            nova_anonimizacao.status = 'Concluído'
            nova_anonimizacao.caminho_arquivo_anonimizado = os.path.basename(path_resultado)
            nova_anonimizacao.caminho_arquivo_mapa = os.path.basename(path_mapa)
            db.session.commit()
            return jsonify({'status': 'sucesso', 'mensagem': f'Arquivo "{filename}" processado com sucesso!'})
        else:
            nova_anonimizacao.status = 'Erro'
            db.session.commit()
            return jsonify({'status': 'erro', 'mensagem': 'Falha ao processar o arquivo. Verifique o formato e os dados.'}), 500

    return jsonify({'status': 'erro', 'mensagem': 'Ocorreu um erro inesperado.'}), 500

@bp.route('/api/start-diagnostic', methods=['POST'])
@login_required
def start_diagnostic():
    data = request.json; user = current_user
    user.nome_empresa = data.get('companyName'); user.numero_funcionarios = data.get('employeeCount'); user.nicho = data.get('companySector'); user.perfil_completo = True
    db.session.commit(); session['user_data'] = data; session['answers'] = {}
    sector = data.get('companySector'); questions_to_ask = list(ADAPTIVE_QUESTIONS['base'])
    if sector in ADAPTIVE_QUESTIONS and 'questions' in ADAPTIVE_QUESTIONS[sector]:
        questions_to_ask.extend(ADAPTIVE_QUESTIONS[sector]['questions'])
    return jsonify(questions_to_ask)

@bp.route('/api/answer', methods=['POST'])
@login_required
def submit_answer():
    data = request.json; answers = session.get('answers', {}); answers[data.get('questionId')] = int(data.get('risk')); session['answers'] = answers
    return jsonify({"status": "ok"})

@bp.route('/api/process-report', methods=['POST'])
@login_required
def process_report():
    if 'user_data' not in session or 'answers' not in session: return jsonify({"error": "Sessão inválida"}), 400
    results = calculate_results(session, get_all_questions()); diag = Diagnostico(score_de_maturidade=results['maturity_score'], json_resultados=json.dumps(results), usuario_id=current_user.id)
    db.session.add(diag)
    for rec in results.get('recommendations', []):
        db.session.add(TarefaConformidade(descricao=rec.get('text'), diagnostico=diag, produto_solucao_link=rec.get('action_url')))
    db.session.commit(); session.pop('user_data', None); session.pop('answers', None)
    return jsonify({'status': 'sucesso', 'redirect_url': url_for('main.relatorio', diagnostico_id=diag.id)})

@bp.route('/api/tutorial-visto', methods=['POST'])
@login_required
def tutorial_visto():
    current_user.viu_tutorial_dashboard = True; db.session.commit()
    return jsonify({'status': 'sucesso'})

@bp.route('/api/dsr/create', methods=['POST'])
@login_required
def create_dsr():
    data = request.get_json(); email = data.get('email_titular'); tipo = data.get('tipo_solicitacao')
    if not email or not tipo: return jsonify({'status': 'erro', 'mensagem': 'Dados incompletos.'}), 400
    protocolo = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    nova_solicitacao = SolicitacaoTitular(protocolo=protocolo, email_titular=email, tipo_solicitacao=tipo, detalhes=data.get('detalhes'), cliente_id=current_user.id)
    db.session.add(nova_solicitacao); log_criacao = SolicitacaoLog(solicitacao=nova_solicitacao, autor=current_user.email, acao=f"Solicitação criada com status 'aberta'.")
    db.session.add(log_criacao); db.session.commit()
    return jsonify({'status': 'sucesso', 'mensagem': f'Solicitação registrada com protocolo {protocolo}.'})

@bp.route('/api/dsr/add_log', methods=['POST'])
@login_required
def add_dsr_log():
    data = request.get_json(); solicitacao_id = data.get('solicitacao_id'); novo_status = data.get('novo_status'); anotacao = data.get('anotacao', '')
    solicitacao = SolicitacaoTitular.query.get(solicitacao_id)
    if solicitacao and solicitacao.cliente_id == current_user.id:
        acao_log = ""
        if novo_status and novo_status != solicitacao.status:
            acao_log += f"Status alterado de '{solicitacao.status.replace('_', ' ')}' para '{novo_status.replace('_', ' ')}'. "; solicitacao.status = novo_status
        if anotacao: acao_log += f"Nota adicionada: '{anotacao}'"
        if acao_log:
            novo_log = SolicitacaoLog(solicitacao=solicitacao, autor=current_user.email, acao=acao_log.strip()); db.session.add(novo_log); db.session.commit()
            return jsonify({'status': 'sucesso', 'mensagem': 'Log adicionado com sucesso.'})
    return jsonify({'status': 'erro'}), 404

@bp.route('/api/dsr/get_logs/<int:solicitacao_id>')
@login_required
def get_dsr_logs(solicitacao_id):
    solicitacao = SolicitacaoTitular.query.get_or_404(solicitacao_id)
    if solicitacao.cliente_id != current_user.id and current_user.role != 'admin': return jsonify({'error': 'Não autorizado'}), 403
    logs = [{'timestamp': log.timestamp.strftime('%d/%m/%Y %H:%M'), 'autor': log.autor, 'acao': log.acao} for log in solicitacao.logs.order_by(SolicitacaoLog.timestamp.asc())]
    return jsonify(logs)


# --- ROTAS DE NAVEGAÇÃO PRINCIPAL ---

@bp.route('/')
def index():
    if current_user.is_authenticated: return redirect(url_for('main.redirecionar_hub'))
    return redirect(url_for('main.login'))

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated: return redirect(url_for('main.redirecionar_hub'))
    if request.method == 'POST':
        user = Usuario.query.filter_by(email=request.form.get('email')).first()
        if user and user.check_password(request.form.get('password')):
            login_user(user)
            return redirect(url_for('main.redirecionar_hub'))
        else:
            flash("Login inválido. Verifique seu e-mail e senha.")
    return render_template('login.html')

@bp.route('/logout')
@login_required
def logout():
    logout_user(); session.clear()
    flash("Você foi desconectado com sucesso.")
    return redirect(url_for('main.login'))

@bp.route('/redirecionar')
@login_required
def redirecionar_hub():
    if current_user.role == 'admin': return redirect(url_for('silvino.dashboard'))
    if Diagnostico.query.filter_by(usuario_id=current_user.id).first():
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('main.diagnostico'))

@bp.route('/dashboard')
@login_required
def dashboard():
    diag = Diagnostico.query.filter_by(usuario_id=current_user.id).order_by(Diagnostico.id.desc()).first()
    if not diag: return redirect(url_for('main.diagnostico'))
    
    progresso_percentual = recalcular_progresso(diag)
    score_atual = recalcular_score(diag, progresso_percentual)
    
    solicitacoes = SolicitacaoTitular.query.filter_by(cliente_id=current_user.id).order_by(SolicitacaoTitular.data_recebimento.desc()).all()
    incidentes_abertos = Incidente.query.filter_by(usuario_id=current_user.id).filter(Incidente.status != 'Diagnóstico Enviado').count()
    tickets_respondidos = TicketDPO.query.filter_by(usuario_id=current_user.id, status='Respondido').count()
    
    return render_template('dashboard.html', 
                           diagnostico_info=diag, 
                           solicitacoes=solicitacoes,
                           score_atual=score_atual,
                           progresso=progresso_percentual,
                           incidentes_abertos=incidentes_abertos,
                           tickets_respondidos=tickets_respondidos)

# --- ROTAS DE FUNCIONALIDADES E CONTEÚDO ---

@bp.route('/diagnostico')
@login_required
def diagnostico():
    if Diagnostico.query.filter_by(usuario_id=current_user.id).first():
        return redirect(url_for('main.dashboard'))
    return render_template('diagnostico.html', logo_base64=LOGO_BASE64)

@bp.route('/planos')
@login_required
def planos():
    return render_template('planos.html')
    
@bp.route('/criar-checkout-session/<plano_id>')
@login_required
def criar_checkout_session(plano_id):
    stripe.api_key = current_app.config['STRIPE_SECRET_KEY']
    try:
        if not current_user.stripe_customer_id:
            customer = stripe.Customer.create(email=current_user.email, name=current_user.nome_empresa)
            current_user.stripe_customer_id = customer.id
            db.session.commit()
        success_url = url_for('main.dashboard', _external=True)
        cancel_url = url_for('main.planos', _external=True)
        checkout_session = stripe.checkout.Session.create(
            customer=current_user.stripe_customer_id,
            payment_method_types=['card'],
            line_items=[{'price': plano_id, 'quantity': 1}],
            mode='subscription',
            success_url=success_url,
            cancel_url=cancel_url,
            client_reference_id=current_user.id
        )
        return redirect(checkout_session.url)
    except Exception as e:
        flash(f"Erro ao comunicar com o gateway de pagamento: {str(e)}")
        return redirect(url_for('main.planos'))

@bp.route('/consultoria', methods=['GET', 'POST'])
@login_required
def consultoria_dpo():
    if not current_user.has_active_subscription():
        flash("Esta é uma funcionalidade exclusiva para assinantes.")
        return redirect(url_for('main.planos'))
    if request.method == 'POST':
        titulo = request.form.get('titulo'); mensagem = request.form.get('mensagem')
        if not titulo or not mensagem:
            flash('Por favor, preencha o título e a mensagem.'); return redirect(url_for('main.consultoria_dpo'))
        novo_ticket = TicketDPO(usuario_id=current_user.id, titulo=titulo, status='Aberto')
        db.session.add(novo_ticket); db.session.flush()
        primeira_mensagem = MensagemTicket(ticket_id=novo_ticket.id, remetente_id=current_user.id, is_admin_remetente=False, conteudo=mensagem)
        db.session.add(primeira_mensagem); db.session.commit()
        flash('Seu ticket foi aberto com sucesso!', 'success'); return redirect(url_for('main.consultoria_dpo'))
    tickets = TicketDPO.query.filter_by(usuario_id=current_user.id).order_by(TicketDPO.updated_at.desc()).all()
    return render_template('consultoria.html', tickets=tickets)
    
@bp.route('/meus-incidentes', methods=['GET', 'POST'])
@login_required
def meus_incidentes():
    if not current_user.has_active_subscription():
        flash("Esta é uma funcionalidade exclusiva para assinantes."); return redirect(url_for('main.planos'))
    
    if request.method == 'POST':
        descricao = request.form.get('descricao_problema')
        if not descricao:
            flash('A descrição do problema é obrigatória.')
            return redirect(url_for('main.meus_incidentes'))

        novo_incidente = Incidente(
            usuario_id=current_user.id,
            descricao_problema=descricao,
            status='Recebido'
        )
        db.session.add(novo_incidente)
        db.session.commit()
        
        print("="*50); print("!!! ALERTA MÁXIMO DE INCIDENTE ACIONADO !!!"); print(f"Cliente: {current_user.email} ({current_user.nome_empresa})"); print(f"Descrição do Problema: {descricao}"); print("="*50)
        
        flash('Alerta de incidente enviado! Nossa equipe de resposta já foi notificada.', 'success')
        return redirect(url_for('main.meus_incidentes'))

    incidentes = Incidente.query.filter_by(usuario_id=current_user.id).order_by(Incidente.created_at.desc()).all()
    return render_template('meus_incidentes.html', incidentes=incidentes)

@bp.route('/anonimizador')
@login_required
def anonimizador():
    if not current_user.has_active_subscription():
        flash("Esta é uma funcionalidade exclusiva para assinantes."); return redirect(url_for('main.planos'))
    historico = Anonimizacao.query.filter_by(usuario_id=current_user.id).order_by(Anonimizacao.created_at.desc()).all()
    return render_template('anonimizador.html', historico=historico)

@bp.route('/download_anonimizado/<int:anonimizacao_id>/<tipo_arquivo>')
@login_required
def download_anonimizado(anonimizacao_id, tipo_arquivo):
    processo = Anonimizacao.query.get_or_404(anonimizacao_id)
    if processo.usuario_id != current_user.id:
        flash("Acesso não autorizado."); return redirect(url_for('main.anonimizador'))

    if tipo_arquivo == 'resultado' and processo.caminho_arquivo_anonimizado:
        return send_from_directory(ANONIMIZADOS_FOLDER, processo.caminho_arquivo_anonimizado, as_attachment=True)
    elif tipo_arquivo == 'mapa' and processo.caminho_arquivo_mapa:
        return send_from_directory(ANONIMIZADOS_FOLDER, processo.caminho_arquivo_mapa, as_attachment=True)
    else:
        flash("Arquivo não encontrado."); return redirect(url_for('main.anonimizador'))

@bp.route('/configuracoes', methods=['GET', 'POST'])
@login_required
def configuracoes():
    if request.method == 'POST':
        form_type = request.form.get('form_type')

        if form_type == 'update_profile':
            current_user.nome_empresa = request.form.get('nome_empresa')
            current_user.numero_funcionarios = request.form.get('numero_funcionarios')
            current_user.nicho = request.form.get('nicho')
            db.session.commit()
            flash('Dados da empresa atualizados com sucesso!', 'success')

        elif form_type == 'change_password':
            senha_atual = request.form.get('senha_atual')
            nova_senha = request.form.get('nova_senha')
            confirmar_senha = request.form.get('confirmar_senha')

            if not current_user.check_password(senha_atual):
                flash('A senha atual está incorreta.', 'danger')
            elif nova_senha != confirmar_senha:
                flash('A nova senha e a confirmação não coincidem.', 'danger')
            elif len(nova_senha) < 6:
                flash('A nova senha deve ter pelo menos 6 caracteres.', 'danger')
            else:
                current_user.set_password(nova_senha)
                db.session.commit()
                flash('Senha alterada com sucesso!', 'success')
        
        return redirect(url_for('main.configuracoes'))
        
    return render_template('configuracoes.html')