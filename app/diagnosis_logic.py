# app/diagnosis_logic.py

LOGO_BASE64 = "data:image/png;base64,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"

ADAPTIVE_QUESTIONS = {
    "base": [
        { 'id': 'dpo', 'category': 'Governança e Responsabilidade', 'text': 'Sua empresa possui um Encarregado de Proteção de Dados (DPO) formalmente nomeado?', 'options': [ { 'text': 'Sim, e sua identidade é publicamente divulgada.', 'risk': 0 }, { 'text': 'Sim, mas sua função não é clara ou divulgada.', 'risk': 5 }, { 'text': 'Não, ainda não nomeamos um.', 'risk': 10 }, { 'text': 'Não sei.', 'risk': 8 } ], 'recommendation': { 'level': 5, 'text': 'Nomear um Encarregado de Proteção de Dados (DPO).', 'why': 'A nomeação do DPO é uma exigência do Art. 41 da LGPD. Sua ausência representa uma não conformidade direta e dificulta a comunicação com a ANPD e os titulares.', 'impact': 'Alto', 'effort': 'Médio' } },
        { 'id': 'policies', 'category': 'Governança e Responsabilidade', 'text': 'Existem políticas de privacidade e proteção de dados claras e acessíveis para clientes e colaboradores?', 'options': [ { 'text': 'Sim, ambas estão implementadas e são revisadas periodicamente.', 'risk': 0 }, { 'text': 'Temos apenas uma política de privacidade externa.', 'risk': 4 }, { 'text': 'As políticas existem, mas não são de fácil acesso ou desatualizadas.', 'risk': 6 }, { 'text': 'Não temos políticas formalizadas.', 'risk': 10 } ], 'recommendation': { 'level': 6, 'text': 'Desenvolver e publicar Políticas de Privacidade e Proteção de Dados.', 'why': 'As políticas formalizam o compromisso da empresa com a privacidade e são essenciais para demonstrar conformidade e transparência para clientes, colaboradores e fiscalizadores.', 'impact': 'Alto', 'effort': 'Médio' } },
        { 'id': 'datamapping', 'category': 'Gerenciamento de Dados', 'text': 'A empresa realizou o mapeamento (inventário) de todos os dados pessoais coletados e seus fluxos?', 'options': [ { 'text': 'Sim, temos um inventário de dados completo e atualizado.', 'risk': 0 }, { 'text': 'O mapeamento foi iniciado, mas não está completo.', 'risk': 6 }, { 'text': 'Temos uma ideia geral, mas sem registro formal.', 'risk': 8 }, { 'text': 'Não, essa atividade não foi realizada.', 'risk': 10 } ], 'recommendation': { 'level': 8, 'text': 'Executar o projeto de Mapeamento e Inventário de Dados.', 'why': 'Sem saber quais dados são tratados, onde estão e para quê são usados, é impossível gerenciar riscos, atender direitos dos titulares ou comprovar a conformidade.', 'impact': 'Crítico', 'effort': 'Alto' } },
        { 'id': 'legalbasis', 'category': 'Gerenciamento de Dados', 'text': 'Para cada atividade de tratamento, a base legal correspondente (ex: consentimento) foi identificada e documentada?', 'options': [ { 'text': 'Sim, para todas as atividades.', 'risk': 0 }, { 'text': 'Para a maioria, mas há processos sem análise.', 'risk': 5 }, { 'text': 'Não, tratamos dados sem documentar a base legal.', 'risk': 10 }, { 'text': 'Não sei o que são bases legais.', 'risk': 10 } ], 'recommendation': { 'level': 9, 'text': 'Analisar e documentar as bases legais para todo o tratamento de dados.', 'why': 'Todo tratamento de dados pessoais precisa ser justificado por uma das 10 bases legais da LGPD. A falta de documentação pode invalidar toda a operação.', 'impact': 'Crítico', 'effort': 'Alto' } },
        { 'id': 'requests', 'category': 'Direitos dos Titulares', 'text': 'Existe um processo para receber e responder às solicitações dos titulares de dados (acesso, correção, etc.)?', 'options': [ { 'text': 'Sim, temos canal e processo para responder no prazo legal.', 'risk': 0 }, { 'text': 'Temos um canal (e-mail), mas o processo interno não é estruturado.', 'risk': 5 }, { 'text': 'Não há um canal específico para isso.', 'risk': 9 }, { 'text': 'Não estamos preparados para receber essas solicitações.', 'risk': 10 } ], 'recommendation': { 'level': 7, 'text': 'Estruturar um processo para gestão dos Direitos dos Titulares.', 'why': 'A LGPD garante direitos aos titulares e estabelece prazos para resposta. Não ter um processo para atendê-los pode gerar multas e danos à reputação da empresa.', 'impact': 'Alto', 'effort': 'Médio' } },
        { 'id': 'accesscontrol', 'category': 'Segurança da Informação', 'text': 'Medidas de controle de acesso (senhas, 2FA, perfis) são aplicadas para limitar o acesso a dados pessoais?', 'options': [ { 'text': 'Sim, aplicamos o princípio do menor privilégio e controles robustos.', 'risk': 0 }, { 'text': 'Temos controles básicos, mas podem ser melhorados.', 'risk': 4 }, { 'text': 'O acesso é compartilhado entre muitos colaboradores.', 'risk': 8 }, { 'text': 'Não há um controle de acesso formal.', 'risk': 10 } ], 'recommendation': { 'level': 8, 'text': 'Implementar e reforçar controles de acesso técnico e organizacional.', 'why': 'Garantir que apenas pessoas autorizadas acessem os dados estritamente necessários é um princípio básico de segurança para prevenir vazamentos e acessos indevidos.', 'impact': 'Alto', 'effort': 'Baixo' } },
        { 'id': 'incident', 'category': 'Segurança da Informação', 'text': 'A empresa possui um plano de resposta a incidentes de segurança (vazamentos)?', 'options': [ { 'text': 'Sim, temos um plano testado e documentado.', 'risk': 0 }, { 'text': 'Temos um plano, mas nunca foi testado.', 'risk': 4 }, { 'text': 'Não temos um plano formal.', 'risk': 9 }, { 'text': 'Não saberíamos como agir em caso de vazamento.', 'risk': 10 } ], 'recommendation': { 'level': 9, 'text': 'Desenvolver um Plano de Resposta a Incidentes de Segurança.', 'why': 'Em caso de vazamento, a rapidez e a eficiência da resposta são cruciais para mitigar danos e cumprir as obrigações de notificação à ANPD e aos titulares.', 'impact': 'Crítico', 'effort': 'Médio' } },
        { 'id': 'vendors', 'category': 'Relação com Terceiros', 'text': 'Contratos com fornecedores que tratam dados (operadores) foram adequados para incluir cláusulas de LGPD?', 'options': [ { 'text': 'Sim, todos os contratos relevantes foram revisados.', 'risk': 0 }, { 'text': 'Alguns contratos foram adequados, mas não todos.', 'risk': 5 }, { 'text': 'Não, os contratos não foram revisados.', 'risk': 10 }, { 'text': 'Não compartilhamos dados com terceiros.', 'risk': 0 } ], 'recommendation': { 'level': 7, 'text': 'Auditar e adequar contratos com fornecedores (operadores).', 'why': 'Sua empresa é responsável pelos atos de seus fornecedores que tratam dados em seu nome. Contratos adequados definem responsabilidades e garantem a conformidade da cadeia.', 'impact': 'Alto', 'effort': 'Alto' } }
    ],
    "Saúde": { "questions": [ { 'id': 'saude_prontuario', 'category': 'Dados de Saúde', 'text': 'Como os prontuários e dados de saúde dos pacientes são armazenados?', 'options': [ { 'text': 'Em sistema eletrônico seguro (PEP) com controle de acesso.', 'risk': 0 }, { 'text': 'Em sistema eletrônico, mas sem auditoria ou controle robusto.', 'risk': 6 }, { 'text': 'Em arquivos físicos com acesso restrito.', 'risk': 4 }, { 'text': 'Em arquivos físicos ou digitais de fácil acesso.', 'risk': 10 } ], 'recommendation': { 'level': 6, 'text': 'Implementar um sistema de Prontuário Eletrônico do Paciente (PEP).', 'why': 'Sistemas PEP centralizam e protegem dados sensíveis de saúde, facilitando a gestão, o controle de acesso e a conformidade com a LGPD.', 'impact': 'Crítico', 'effort': 'Alto' } }, { 'id': 'saude_sensivel', 'category': 'Dados de Saúde', 'text': 'Sua clínica/hospital coleta dados sensíveis (genéticos, biométricos) e obtém consentimento específico para seu uso?', 'options': [ { 'text': 'Sim, para todos os casos, com consentimento destacado.', 'risk': 0 }, { 'text': 'Apenas para alguns procedimentos, não é um padrão.', 'risk': 5 }, { 'text': 'Não obtemos um consentimento específico para dados sensíveis.', 'risk': 10 } ], 'recommendation': { 'level': 5, 'text': 'Revisar formulários para obter consentimento específico para dados sensíveis.', 'why': 'Dados de saúde são sensíveis e exigem um consentimento claro, livre e informado para cada finalidade de tratamento, como pesquisa ou compartilhamento.', 'impact': 'Crítico', 'effort': 'Médio' } } ] },
    "Tecnologia": { "questions": [ { 'id': 'tec_dev_sec', 'category': 'Desenvolvimento Seguro', 'text': 'Sua empresa aplica práticas de desenvolvimento seguro (Security by Design)?', 'options': [ { 'text': 'Sim, desde a concepção do produto.', 'risk': 0 }, { 'text': 'Temos algumas práticas, mas não é um processo formal.', 'risk': 5 }, { 'text': 'Não, a segurança é tratada apenas após o desenvolvimento.', 'risk': 10 } ], 'recommendation': { 'level': 5, 'text': 'Adotar um framework de Security by Design.', 'why': 'Integrar a segurança desde o início do ciclo de vida do desenvolvimento reduz vulnerabilidades e custos de correção, além de ser um requisito da LGPD.', 'impact': 'Alto', 'effort': 'Médio' } }, { 'id': 'tec_log', 'category': 'Segurança da Informação', 'text': 'Os logs de acesso e modificação em seus sistemas são armazenados de forma segura e por um período adequado?', 'options': [ { 'text': 'Sim, temos uma política de logs e auditoria.', 'risk': 0 }, { 'text': 'Os logs existem, mas não são gerenciados ou revisados.', 'risk': 6 }, { 'text': 'Não temos uma política de logs.', 'risk': 10 } ], 'recommendation': { 'level': 6, 'text': 'Implementar uma política de gestão e revisão de logs.', 'why': 'Logs são essenciais para investigar incidentes de segurança, identificar acessos indevidos e comprovar a conformidade em auditorias.', 'impact': 'Alto', 'effort': 'Médio' } } ] },
    "Financeiro": { "questions": [ { 'id': 'fin_fraude', 'category': 'Prevenção à Fraude', 'text': 'As atividades de tratamento de dados para prevenção à fraude estão bem documentadas e justificadas pelo legítimo interesse?', 'options': [ { 'text': 'Sim, temos um relatório de impacto e documentação completa.', 'risk': 0 }, { 'text': 'Tratamos dados para esta finalidade, mas sem documentação robusta.', 'risk': 7 }, { 'text': 'Não realizamos tratamento de dados para prevenção à fraude.', 'risk': 3 } ], 'recommendation': { 'level': 7, 'text': 'Elaborar um Relatório de Impacto à Proteção de Dados (RIPD) para atividades de prevenção à fraude.', 'why': 'O RIPD é fundamental para demonstrar que o tratamento de dados para prevenção à fraude é necessário, proporcional e que os riscos aos titulares foram mitigados.', 'impact': 'Alto', 'effort': 'Médio' } } ] },
    "Varejo": { "questions": [ { 'id': 'var_fidelidade', 'category': 'Marketing e Vendas', 'text': 'Seu programa de fidelidade tem uma política clara sobre o uso dos dados de compra dos clientes?', 'options': [ { 'text': 'Sim, com consentimento específico e transparente.', 'risk': 0 }, { 'text': 'É mencionado nos termos de uso, mas de forma genérica.', 'risk': 5 }, { 'text': 'Não há uma política clara sobre isso.', 'risk': 9 } ], 'recommendation': { 'level': 5, 'text': 'Revisar e destacar a política de privacidade do programa de fidelidade.', 'why': 'A transparência sobre como os dados de compra são usados para marketing e perfilamento é crucial para a validade do consentimento e a confiança do cliente.', 'impact': 'Médio', 'effort': 'Baixo' } } ] },
    "Educação": { "questions": [ { 'id': 'edu_alunos', 'category': 'Dados de Alunos', 'text': 'Como é obtido o consentimento para tratamento de dados de menores de idade (alunos)?', 'options': [ { 'text': 'Obtemos consentimento específico e em destaque de um dos pais ou responsável legal.', 'risk': 0 }, { 'text': 'O consentimento está incluído no contrato de matrícula.', 'risk': 6 }, { 'text': 'Não temos um processo formal para isso.', 'risk': 10 } ], 'recommendation': { 'level': 6, 'text': 'Criar um termo de consentimento específico para dados de menores.', 'why': 'A LGPD exige que o consentimento para dados de crianças e adolescentes seja específico, em destaque e dado por pelo menos um dos pais ou pelo responsável legal.', 'impact': 'Crítico', 'effort': 'Médio' } } ] },
    "Marketing": { "questions": [ { 'id': 'mkt_leads', 'category': 'Gestão de Leads', 'text': 'Sua base de contatos (leads) tem origem comprovada e base legal definida para cada comunicação?', 'options': [ { 'text': 'Sim, cada lead tem sua origem e consentimento registrados.', 'risk': 0 }, { 'text': 'Temos a base, mas não um controle rigoroso da origem/consentimento.', 'risk': 7 }, { 'text': 'Compramos ou utilizamos listas de terceiros sem verificação.', 'risk': 10 } ], 'recommendation': { 'level': 7, 'text': 'Higienizar a base de leads e implementar um sistema de gestão de consentimento.', 'why': 'Enviar comunicações sem base legal ou consentimento válido pode gerar multas e danos à reputação. É essencial comprovar a origem e a permissão de cada contato.', 'impact': 'Alto', 'effort': 'Alto' } } ] },
    "Outro": { "questions": [] }
}

benchmarks = { 'Tecnologia': { 'score': 65, 'ideal_score': 95, 'success_case': "Uma startup de SaaS implementou um 'Portal da Privacidade' onde os usuários podem gerenciar seus dados, consentimentos e solicitar exclusão com um clique. Isso aumentou a confiança do cliente e se tornou um diferencial de venda.", 'risk_case': "Uma empresa de software foi multada após um vazamento que expôs clientes. A investigação revelou que a base de dados de desenvolvimento não era anonimizada e possuía controles de acesso frágeis, um risco que poderia ter sido evitado." }, 'Saúde': { 'score': 55, 'ideal_score': 95, 'success_case': "Uma rede de clínicas implementou um sistema de gestão com segregação de dados e log de acesso, permitindo auditorias precisas. Isso otimizou o atendimento e fortaleceu a segurança dos dados sensíveis dos pacientes.", 'risk_case': "Um hospital sofreu um ataque de ransomware devido ao compartilhamento de credenciais de acesso a sistemas legados. A falta de um plano de resposta a incidentes resultou em dias de inatividade e um grande prejuízo financeiro e reputacional." }, 'Financeiro': { 'score': 70, 'ideal_score': 95, 'success_case': "Uma fintech adotou processos robustos de anonimização para treinar seus algoritmos de crédito. Isso permitiu inovar em seus produtos sem expor dados pessoais dos clientes, alinhando-se à LGPD e às normas do Bacen.", 'risk_case': "Uma consultoria financeira foi penalizada por usar dados de clientes para fins de marketing sem uma base legal adequada, baseando-se apenas na relação contratual, o que foi considerado um desvio de finalidade pela autoridade fiscalizadora." }, 'Varejo': { 'score': 60, 'ideal_score': 95, 'success_case': "Um e-commerce reformulou seu programa de fidelidade para ser totalmente transparente, com um painel onde o cliente gerencia seus dados e preferências de comunicação. A adesão voluntária ao novo programa superou as expectativas.", 'risk_case': "Uma grande rede varejista foi processada por cruzar dados de compras da loja física com a navegação no site sem o consentimento claro do titular, resultando em uma multa e na obrigação de excluir a base de dados consolidada." }, 'Educação': { 'score': 50, 'ideal_score': 95, 'success_case': "Uma escola criou um aditivo contratual e uma política de privacidade específica para o tratamento de dados de alunos, com uma linguagem clara para os pais e responsáveis, que elogiaram a iniciativa e transparência.", 'risk_case': "Uma universidade foi notificada por utilizar fotos de alunos em campanhas publicitárias em redes sociais sem ter obtido um consentimento específico para essa finalidade, baseando-se apenas na autorização genérica da matrícula." }, 'Marketing': { 'score': 45, 'ideal_score': 95, 'success_case': "Uma agência implementou uma plataforma de gestão de consentimento (CMP) para seus clientes, garantindo o registro e a validade de cada autorização para comunicação. Isso reduziu drasticamente as taxas de descadastro e reclamações.", 'risk_case': "Uma empresa foi multada por manter em sua base de e-mail marketing contatos que já haviam solicitado a exclusão de seus dados, falhando em garantir o direito de oposição do titular e evidenciando falta de processos internos." }, 'Outro': { 'score': 50, 'ideal_score': 95, 'success_case': "Uma indústria promoveu treinamentos de conscientização sobre a LGPD para todos os seus colaboradores, do chão de fábrica ao escritório. Isso reduziu incidentes internos, como o envio de planilhas com dados pessoais para e-mails incorretos.", 'risk_case': "Um escritório de contabilidade sofreu um vazamento de dados de seus clientes após um colaborador ter seu notebook furtado. O dispositivo não possuía criptografia de disco, expondo dezenas de declarações de imposto de renda." } }

PDF_TEMPLATE_STRING = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Relatório de Maturidade LGPD</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');
        @page { size: letter; margin: 0; }
        @page content_frame { left: 50pt; top: 50pt; width: 512pt; height: 692pt; }
        body { font-family: 'Inter', sans-serif; color: #374151; font-size: 10pt; }
        .cover { display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; height: 100%; background-color: #0D263E; color: white; }
        .cover img { height: 50px; margin-bottom: 40px; }
        .cover h1 { font-size: 28pt; margin: 0; font-weight: 800; letter-spacing: -1px; }
        .cover h2 { font-size: 16pt; margin: 20px 0; font-weight: 500; color: #E5E7EB; }
        .cover p { font-size: 11pt; color: #9CA3AF; position: absolute; bottom: 50pt; width: 100%; }
        .content-page { page-break-before: always; template: content_frame; }
        h3 { font-size: 18pt; color: #0D263E; border-bottom: 2px solid #00A9E0; padding-bottom: 8px; margin-bottom: 25px; font-weight: 800; }
        .grid-container { display: grid; grid-template-columns: 1fr 1.8fr; gap: 25px; }
        .card { background-color: #F9FAFB; border: 1px solid #E5E7EB; border-radius: 12px; padding: 25px; page-break-inside: avoid; }
        .score-card .label { font-size: 9pt; color: #6B7280; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px;}
        .score-card .score { font-size: 44pt; font-weight: 900; color: #111827; line-height: 1.1; }
        .score-card .level { font-size: 14pt; font-weight: 700; margin-top: 5px; }
        .summary-card b { color: #111827; }
        .summary-card ul { padding-left: 20px; margin: 10px 0; color: #4B5563; }
        .summary-card li { margin-bottom: 5px; }
        .rec-card { border: 1px solid #E5E7EB; border-radius: 12px; margin: 0 0 15px 0; page-break-inside: avoid; }
        .rec-card-header { padding: 20px; }
        .rec-card-header h4 { font-size: 12pt; margin: 0; color: #111827; font-weight: 700; }
        .rec-card-header p { font-size: 9pt; color: #4B5563; margin-top: 8px; line-height: 1.5; }
        .rec-card-footer { padding: 12px 20px; background-color: #F9FAFB; border-top: 1px solid #E5E7EB; font-size: 9pt; font-weight: 600; }
        .footer-fixed { position: fixed; bottom: -20pt; width: 512pt; text-align: center; color: #9CA3AF; font-size: 8pt; }
        .cta-card { background-color: #e0f2fe; border: 1px solid #7dd3fc; border-radius: 12px; padding: 25px; page-break-inside: avoid; margin-top: 25px; }
        .cta-card h4 { font-size: 12pt; margin: 0; color: #0c4a6e; font-weight: 700; }
        .cta-card p { font-size: 10pt; color: #075985; margin-top: 8px; line-height: 1.5; }
    </style>
</head>
<body>
    <div class="cover">
        <img src="{{ logo_base64 }}" alt="Data Dops Logo">
        <h1>Relatório de Maturidade LGPD</h1>
        <h2>Preparado para: {{ user_data.companyName }}</h2>
        <p>Relatório gerado em: {{ generation_date }}</p>
    </div>
    <div class="content-page">
        <div class="footer-fixed">Relatório Confidencial | Gerado por Data Dops | Página <pdf:pagecount></div>
        <h3>Diagnóstico Geral</h3>
        <div class="grid-container">
            <div class="card score-card" style="text-align: center;">
                <p class="label">Sua Pontuação</p>
                <p class="score">{{ results.maturity_score }}</p>
                <p class="level" style="color: {{ results.risk_level.color_hex }};">{{ results.risk_level.text }}</p>
                <hr style="margin: 20px 0; border-color: #E5E7EB; border-style: solid; border-width: 0.5px;">
                <p class="label">Média do Setor ({{ user_data.companySector }})</p>
                <p class="score" style="font-size: 32pt; color:#00A9E0;">{{ results.benchmark_score }}</p>
            </div>
            <div class="card summary-card">
                <b>Análise de Risco por Categoria:</b>
                <ul>
                {% for label, data in results.chart_data.items() %}
                    <li><b>{{ label }}:</b> {{ "%.0f"|format(data) }}% de risco identificado.</li>
                {% endfor %}
                </ul>
                <b>Resumo Executivo:</b>
                <p style="font-size: 10pt; line-height: 1.5;">{{ results.summary_text_clean | safe }}</p>
            </div>
        </div>
        <h3>Plano de Ação Personalizado</h3>
        {% for rec in results.recommendations %}
        <div class="rec-card">
            <div class="rec-card-header">
                <h4>{{ rec.text }}</h4>
                <p>{{ rec.why }}</p>
            </div>
            <div class="rec-card-footer">
                <span style="margin-right: 20px;"><b>Impacto:</b> <span style="font-weight: 800; color: {{ rec.impact_color_hex }}">{{ rec.impact }}</span></span>
                <span><b>Esforço:</b> <span style="font-weight: 800; color: {{ rec.effort_color_hex }}">{{ rec.effort }}</span></span>
                {% if rec.is_quick_win %} <span style="font-weight: 800; color: #16a34a; margin-left: 20px;">🏆 AÇÃO RÁPIDA</span>{% endif %}
            </div>
        </div>
        {% endfor %}
        {% if results.show_upsell %}
        <div class="cta-card">
            <h4>{{ results.upsell_opportunity.title }}</h4>
            <p>{{ results.upsell_opportunity.text }}</p>
            <p style="margin-top: 15px; text-align: center; font-weight: 700;"><a href="{{ results.upsell_opportunity.action_url }}" style="color: #0369a1; text-decoration: none;">{{ results.upsell_opportunity.action_text }}</a></p>
        </div>
        {% endif %}
    </div>
</body>
</html>
"""

def get_all_questions():
    all_q = {}
    for q in ADAPTIVE_QUESTIONS['base']:
        all_q[q['id']] = q
    for sector in ADAPTIVE_QUESTIONS:
        if 'questions' in ADAPTIVE_QUESTIONS[sector]:
            for q in ADAPTIVE_QUESTIONS[sector]['questions']:
                all_q[q['id']] = q
    return all_q

def calculate_results(session, all_questions_dict):
    user_data = session.get('user_data', {})
    answers = session.get('answers', {})
    
    questions_answered = [all_questions_dict[qid] for qid in answers.keys() if qid in all_questions_dict]

    total_risk = sum(answers.values())
    max_risk = len(questions_answered) * 10 if questions_answered else 1
    maturity_score = round(((max_risk - total_risk) / max_risk) * 100)

    if maturity_score < 30: risk_level = {'text': 'Nível Crítico', 'color_class': 'text-red-600', 'color_hex': '#be123c'}
    elif maturity_score < 50: risk_level = {'text': 'Nível Alto', 'color_class': 'text-orange-500', 'color_hex': '#f59e0b'}
    elif maturity_score < 75: risk_level = {'text': 'Nível Moderado', 'color_class': 'text-yellow-500', 'color_hex': '#facc15'}
    else: risk_level = {'text': 'Nível Baixo', 'color_class': 'text-green-600', 'color_hex': '#16a34a'}

    sector_data = benchmarks.get(user_data.get('companySector'), benchmarks['Outro'])
    comparison_text = '✅ <span class="text-green-600">Acima da média do setor</span>' if maturity_score >= sector_data['score'] else '⚠️ <span class="text-orange-500">Abaixo da média do setor</span>'

    risk_by_category = {}
    category_count = {}
    for q in questions_answered:
        risk = answers.get(q['id'], 10)
        risk_by_category[q['category']] = risk_by_category.get(q['category'], 0) + risk
        category_count[q['category']] = category_count.get(q['category'], 0) + 1
    
    chart_labels = list(risk_by_category.keys())
    chart_data_values = [(risk_by_category[cat] / (category_count[cat] * 10)) * 100 for cat in chart_labels]

    recommendations = []
    priority_map = { 10: {'l': 'Crítica', 'c': 'red'}, 9: {'l': 'Crítica', 'c': 'red'}, 8: {'l': 'Alta', 'c': 'orange'}, 7: {'l': 'Alta', 'c': 'orange'}, 6: {'l': 'Média', 'c': 'yellow'}, 5: {'l': 'Média', 'c': 'yellow'}}
    impact_color_map = { 'Crítico': 'red-600', 'Alto': 'orange-500', 'Médio': 'yellow-500' }
    effort_color_map = { 'Alto': 'red-600', 'Médio': 'orange-500', 'Baixo': 'green-600' }
    impact_color_hex_map = { 'Crítico': '#be123c', 'Alto': '#f59e0b', 'Médio': '#facc15' }
    effort_color_hex_map = { 'Alto': '#be123c', 'Médio': '#f59e0b', 'Baixo': '#16a34a' }

    sorted_recs = sorted(questions_answered, key=lambda q: answers.get(q['id'], 0), reverse=True)
    
    for rec_data in sorted_recs:
        risk_value = answers.get(rec_data['id'], 0)
        if risk_value >= rec_data['recommendation']['level']:
            rec = rec_data['recommendation'].copy()
            rec['priority'] = priority_map.get(risk_value, {'l': 'Baixa', 'c': 'blue'})
            rec['impact_color'] = impact_color_map.get(rec['impact'])
            rec['effort_color'] = effort_color_map.get(rec['effort'])
            rec['impact_color_hex'] = impact_color_hex_map.get(rec['impact'])
            rec['effort_color_hex'] = effort_color_hex_map.get(rec['effort'])
            rec['is_quick_win'] = (rec['impact'] in ['Alto', 'Crítico']) and (rec['effort'] in ['Baixo', 'Médio'])
            recommendations.append(rec)
    
    sorted_categories = sorted(risk_by_category.keys(), key=lambda k: risk_by_category[k]/category_count[k], reverse=True)
    summary_text_html = f"Sua análise indica pontos de atenção principalmente em <b>{sorted_categories[0]}</b> e <b>{sorted_categories[1]}</b>. Recomendamos focar nas ações com selo de <span class='font-bold text-green-600'>🏆 Ação Rápida</span> para obter os melhores resultados iniciais."
    summary_text_clean = f"Sua análise indica pontos de atenção principalmente em {sorted_categories[0]} e {sorted_categories[1]}. Recomendamos focar nas ações com selo de Ação Rápida para obter os melhores resultados iniciais."
    
    show_upsell = False
    upsell_opportunity = {}
    risk_incident = answers.get('incident', 0)
    if risk_incident >= 9:
        show_upsell = True
        upsell_opportunity = {
            "title": "Oportunidade: Plano de Resposta a Incidentes",
            "text": "Sua preparação para incidentes de segurança é um ponto crítico. Um vazamento de dados pode paralisar sua operação. Nossa consultoria especializada desenha e implementa um Plano de Resposta a Incidentes sob medida para o seu negócio. Esteja preparado antes que seja tarde demais.",
            "action_text": "[AGENDAR CONSULTORIA ESTRATÉGICA]",
            "action_url": "https://calendly.com/seu-link"
        }
    
    return {
        "maturity_score": maturity_score,
        "risk_level": risk_level,
        "benchmark_score": sector_data['score'],
        "ideal_score": sector_data['ideal_score'],
        "comparison_text": comparison_text,
        "chart_data": dict(zip(chart_labels, chart_data_values)),
        "chart_data_for_js": {"labels": chart_labels, "data": chart_data_values},
        "summary_text": summary_text_html,
        "summary_text_clean": summary_text_clean,
        "benchmark": sector_data,
        "recommendations": recommendations,
        "show_upsell": show_upsell,
        "upsell_opportunity": upsell_opportunity
    }