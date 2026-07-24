import json
import random
from django.shortcuts import get_object_or_404, redirect, render
from .models import PartidaJogoDaForca, PartidaJogoDaVelha, TarefaKanban, BatalhaNaval

import math

# --- LÓGICA DO JOGO DA VELHA (Matriz 3x3) ---

COMBINACOES_VITORIA = (
    # Linhas
    (0, 1, 2),
    (3, 4, 5),
    (6, 7, 8),
    # Colunas
    (0, 3, 6),
    (1, 4, 7),
    (2, 5, 8),
    # Diagonais
    (0, 4, 8),
    (2, 4, 6),
)


def verificar_vencedor(tabuleiro):
    """Verifica se há um vencedor retornando 'X', 'O' ou None."""
    for a, b, c in COMBINACOES_VITORIA:
        if tabuleiro[a] == tabuleiro[b] == tabuleiro[c] != ".":
            return tabuleiro[a]
    return None


def jogo_view(request):
    partida, _ = PartidaJogoDaVelha.objects.get_or_create(id=1)

    if request.method == "POST":
        # 1. Trata ação de Reiniciar
        if request.POST.get("reiniciar"):
            partida.tabuleiro = "........."
            partida.jogador_atual = "X"
            partida.vencedor = ""
            partida.finalizado = False
            partida.save()
            return redirect("jogo")

        # 2. Obtém a posição (aceita índice linear 'posicao' OU 'x,y')
        posicao = -1
        if "posicao" in request.POST:
            val = request.POST.get("posicao", "")
            if "," in str(val):
                try:
                    x, y = map(int, val.split(","))
                    posicao = x * 3 + y
                except ValueError:
                    posicao = -1
            else:
                try:
                    posicao = int(val)
                except (ValueError, TypeError):
                    posicao = -1
        elif "x" in request.POST and "y" in request.POST:
            try:
                x = int(request.POST.get("x"))
                y = int(request.POST.get("y"))
                posicao = x * 3 + y
            except (ValueError, TypeError):
                posicao = -1

        # 3. Processa a jogada válida
        if (
            0 <= posicao < 9
            and not partida.finalizado
            and partida.tabuleiro[posicao] == "."
        ):
            tab_list = list(partida.tabuleiro)
            tab_list[posicao] = partida.jogador_atual
            nova_string = "".join(tab_list)

            partida.tabuleiro = nova_string
            vencedor = verificar_vencedor(nova_string)

            if vencedor:
                partida.vencedor = vencedor
                partida.finalizado = True
            elif "." not in nova_string:
                partida.vencedor = "Empate"
                partida.finalizado = True
            else:
                partida.jogador_atual = "O" if partida.jogador_atual == "X" else "X"

            partida.save()

        return redirect("jogo")

    # Monta a estrutura da matriz 3x3 enviando x, y, idx e valor
    matriz_com_indices = [
        [
            {
                "x": i,
                "y": j,
                "idx": i * 3 + j,
                "valor": partida.tabuleiro[i * 3 + j],
            }
            for j in range(3)
        ]
        for i in range(3)
    ]

    contexto = {
        "matriz": matriz_com_indices,
        "partida": partida,
    }
    return render(request, "atividades/jogo.html", contexto)


def reiniciar_jogo(request):
    """Rota direta/auxiliar para resetar a partida se chamada via URL."""
    PartidaJogoDaVelha.objects.filter(id=1).update(
        tabuleiro=".........", jogador_atual="X", vencedor="", finalizado=False
    )
    return redirect("jogo")


# --- LÓGICA DO QUADRO KANBAN ---


def kanban_view(request):
    colunas = {"backlog": [], "todo": [], "doing": [], "done": []}

    for tarefa in TarefaKanban.objects.all():
        if tarefa.status in colunas:
            colunas[tarefa.status].append(tarefa)

    contexto = {
        "kanban": colunas,
        **colunas,
    }
    return render(request, "atividades/kanban.html", contexto)


def mover_tarefa(request, tarefa_id, novo_status):
    tarefa = get_object_or_404(TarefaKanban, id=tarefa_id)
    status_validos = {"backlog", "todo", "doing", "done"}
    if novo_status in status_validos:
        tarefa.status = novo_status
        tarefa.save()

    return redirect("kanban")


def adicionar_tarefa(request):
    if request.method == "POST":
        titulo = request.POST.get("titulo", "").strip()
        if titulo:
            TarefaKanban.objects.create(titulo=titulo, status="backlog")
    return redirect("kanban")


# --- LÓGICA DA BATALHA NAVAL ---


def iniciar_batalha_naval(request):
    """Cria uma nova partida com 5 navios em posições aleatórias no plano (-4 a 4)."""
    posicoes_navios = []
    while len(posicoes_navios) < 5:
        p = {"x": random.randint(-4, 4), "y": random.randint(-4, 4)}
        if p not in posicoes_navios:
            posicoes_navios.append(p)

    partida = BatalhaNaval.objects.create(navios=posicoes_navios, tiros=[])

    return render(
        request,
        "atividades/batalha_naval.html",
        {"partida": partida, "grade": range(-5, 6)},
    )


def disparar_parabola(request, partida_id):
    partida = get_object_or_404(BatalhaNaval, id=partida_id)

    try:
        a = float(request.POST.get("a", 0))
        b = float(request.POST.get("b", 0))
        c = float(request.POST.get("c", 0))
    except ValueError:
        a, b, c = 0.0, 0.0, 0.0

    # 1. Posições discretas para a Matriz
    pontos_atingidos = []
    for x in range(-5, 6):
        y_calc = (a * (x**2)) + (b * x) + c
        if -5 <= y_calc <= 5:
            pontos_atingidos.append({"x": x, "y": int(round(y_calc))})

    # 2. Dados contínuos para Chart.js (passo 0.2)
    curva_grafico = []
    x_val = -5.0
    while x_val <= 5.0:
        y_val = (a * (x_val**2)) + (b * x_val) + c
        if -5.5 <= y_val <= 5.5:
            curva_grafico.append({"x": round(x_val, 2), "y": round(y_val, 2)})
        x_val += 0.2

    # Actualiza pontuação
    novos_acertos = 0
    tiros_atualizados = list(partida.tiros)
    for ponto in pontos_atingidos:
        if ponto not in tiros_atualizados:
            tiros_atualizados.append(ponto)
            if ponto in partida.navios:
                novos_acertos += 1

    partida.tiros = tiros_atualizados
    partida.pontuacao += novos_acertos * 10
    partida.save()

    contexto = {
        "partida": partida,
        "grade": range(-5, 6),
        "coeficientes": f"a={a}, b={b}, c={c}",
        "curva_json": json.dumps(curva_grafico),
        "navios_json": json.dumps(partida.navios),
        "tiros_json": json.dumps(partida.tiros),
    }
    return render(request, "atividades/partials/tabuleiro_batalha.html", contexto)


# --- LÓGICA DO JOGO DA FORCA ---

# --- BANCO DE PALAVRAS E CHARADAS TECH ---

PALAVRAS_FORCA = [
    # Redes de Computadores
    {
        "palavra": "ROOTEADOR",
        "dica": "O que encaminha pacotes entre redes e te dá acesso ao Wi-Fi?",
    },
    {
        "palavra": "IP",
        "dica": "Sou o endereço lógico único que identifica seu dispositivo na rede. Quem sou eu?",
    },
    {
        "palavra": "FIREWALL",
        "dica": "Fico na fronteira protegendo a rede contra acessos não autorizados. Quem sou?",
    },
    {
        "palavra": "LATENCIA",
        "dica": "Sou o tempo que o pacote demora para ir e voltar. Quando sou alta, o jogo trava!",
    },
    # Desenvolvimento de Software
    {
        "palavra": "ALGORITMO",
        "dica": "Sou uma sequência finita de passos para resolver um problema. O que sou?",
    },
    {
        "palavra": "REFATORACAO",
        "dica": "Melhoro a estrutura interna do código sem alterar seu comportamento externo. O que é?",
    },
    {
        "palavra": "BACKEND",
        "dica": "Moro no servidor, cuido dos dados e das regras de negócio. O que sou?",
    },
    {
        "palavra": "FRONTEND",
        "dica": "Cuido da interface, dos botões e do que o usuário vê na tela. O que sou?",
    },
    {
        "palavra": "BUG",
        "dica": "Sou um erro inesperado no código que deixa os devs de cabelo em pé. Quem sou?",
    },
    # Metodologias Ágeis
    {
        "palavra": "SCRUM",
        "dica": "Framework ágil que organiza o trabalho em ciclos chamados Sprints. Qual é?",
    },
    {
        "palavra": "KANBAN",
        "dica": "Utilizo cartões em colunas visuais para limitar o trabalho em andamento. Quem sou?",
    },
    {
        "palavra": "DAILY",
        "dica": "Reunião diária e rápida de 15 minutos do time ágil. Qual o nome?",
    },
    {
        "palavra": "SPRINT",
        "dica": "Ciclo de tempo fixo no Scrum onde o time desenvolve uma entrega. O que é?",
    },
    # Carreira e Soft Skills
    {
        "palavra": "NETWORKING",
        "dica": "Construção de uma rede de contatos profissionais. O que é?",
    },
    {
        "palavra": "PORTFOLIO",
        "dica": "Coleção de projetos que demonstra na prática o que você sabe fazer. O que é?",
    },
    {
        "palavra": "FEEDBACK",
        "dica": "Retorno construtivo sobre o desempenho ou trabalho de alguém. O que é?",
    },
    # Linguagens de Programação
    {
        "palavra": "PYTHON",
        "dica": "Linguagem famosa pela sintaxe limpa, inteligência artificial e web com Django. Qual é?",
    },
    {
        "palavra": "JAVASCRIPT",
        "dica": "Linguagem que dá vida e interatividade às páginas da Web. Qual é?",
    },
    {
        "palavra": "PHP",
        "dica": "Linguagem server-side tradicional muito usada em sistemas web e Laravel. Qual é?",
    },
    {
        "palavra": "SQL",
        "dica": "Linguagem padrão para fazer consultas em bancos de dados relacionais. Qual é?",
    },
]


def forca_view(request):
    partida, criada = PartidaJogoDaForca.objects.get_or_create(id=1)

    # Se foi criada agora, escolhe uma palavra inicial
    if criada:
        item = random.choice(PALAVRAS_FORCA)
        partida.palavra_secreta = item["palavra"]
        partida.dica = item["dica"]
        partida.save()

    if request.method == "POST":
        # Botão de reiniciar/novo jogo
        if request.POST.get("reiniciar"):
            item = random.choice(PALAVRAS_FORCA)
            partida.palavra_secreta = item["palavra"]
            partida.dica = item["dica"]
            partida.letras_chutadas = ""
            partida.finalizado = False
            partida.vencedor = False
            partida.save()
            return redirect("forca")

        # Recebe o chute (letra)
        chute = request.POST.get("letra", "").strip().upper()

        if chute and len(chute) == 1 and chute.isalpha() and not partida.finalizado:
            lista_chutes = (
                [l.strip() for l in partida.letras_chutadas.split(",") if l.strip()]
                if partida.letras_chutadas
                else []
            )

            if chute not in lista_chutes:
                lista_chutes.append(chute)
                partida.letras_chutadas = ",".join(lista_chutes)

                # Calcula erros cometidos até agora
                erros = sum(1 for l in lista_chutes if l not in partida.palavra_secreta)

                # Verifica se adivinhou a palavra inteira
                ganhou = all(l in lista_chutes for l in partida.palavra_secreta)

                if ganhou:
                    partida.vencedor = True
                    partida.finalizado = True
                elif erros >= partida.tentativas_maximas:
                    partida.vencedor = False
                    partida.finalizado = True

                partida.save()

        return redirect("forca")

    # Tratamento das letras para renderização no template
    chutes = (
        [l.strip() for l in partida.letras_chutadas.split(",") if l.strip()]
        if partida.letras_chutadas
        else []
    )

    # Monta a palavra oculta: 'P _ T H O N'
    palavra_oculta = [
        letra if letra in chutes else "_" for letra in partida.palavra_secreta
    ]

    erros = sum(1 for l in chutes if l not in partida.palavra_secreta)
    tentativas_restantes = partida.tentativas_maximas - erros

    # Alfabeto para gerar os botões de A a Z
    import string

    alfabeto = [{"letra": l, "usada": l in chutes} for l in string.ascii_uppercase]

    contexto = {
        "partida": partida,
        "palavra_oculta": palavra_oculta,
        "tentativas_restantes": tentativas_restantes,
        "erros": erros,
        "alfabeto": alfabeto,
    }
    return render(request, "atividades/forca.html", contexto)


def mapear_quadrante(x, y):
    """Mapeia o quadrante ou eixo no Plano Cartesiano."""
    if x > 0 and y > 0:
        return "1º Quadrante"
    elif x < 0 and y > 0:
        return "2º Quadrante"
    elif x < 0 and y < 0:
        return "3º Quadrante"
    elif x > 0 and y < 0:
        return "4º Quadrante"
    elif x == 0 and y != 0:
        return "Eixo Y"
    elif y == 0 and x != 0:
        return "Eixo X"
    else:
        return "Origem (0,0)"


def plano_cartesiano_view(request):
    # Parâmetros padrão: f(x) = 1 * 2^x
    a = float(request.GET.get("a", 1))
    b = float(request.GET.get("b", 2))

    pontos = []
    x = -3.0

    # Estrutura de repetição (loop while) conforme o plano de recuperação
    while x <= 3.0:
        y = round(a * (b**x), 2)
        quadrante = mapear_quadrante(x, y)

        # Mapeamento de coordenadas reais para o SVG de 400x400 px
        # Origem (0,0) no SVG fica em (200, 200)
        svg_x = round(200 + (x * 40), 1)
        svg_y = round(200 - (y * 20), 1)

        pontos.append(
            {
                "x": round(x, 1),
                "y": y,
                "quadrante": quadrante,
                "svg_x": svg_x,
                "svg_y": svg_y,
            }
        )
        x += 1.0

    context = {
        "a": a,
        "b": b,
        "pontos": pontos,
    }
    return render(request, "atividades/plano_cartesiano.html", context)


def decodificador_log_view(request):
    # Desafio de Atenuação de Sinal Wireless (Decibéis)
    # Fórmula: dB = 10 * log10(P1 / P2)
    p1 = request.POST.get("p1", None)
    p2 = request.POST.get("p2", None)
    resposta_usuario = request.POST.get("resposta", None)

    mensagem = None
    sucesso = False

    # Valores padrão para o desafio se não forem enviados via POST
    if not p1 or not p2:
        p1 = 1000  # Potência de entrada (mW)
        p2 = 10  # Potência de saída (mW)
    else:
        p1 = float(p1)
        p2 = float(p2)

    # Cálculo do valor exato de dB
    db_exato = round(10 * math.log10(p1 / p2), 2)

    if request.method == "POST" and resposta_usuario:
        try:
            val = float(resposta_usuario)
            if math.isclose(val, db_exato, rel_tol=1e-2):
                sucesso = True
                mensagem = (
                    f"🔓 ACESSO CONCEDIDO! Sinal atenuado em {db_exato} dB. "
                    f"Propriedade aplicada: log10({p1}/{p2}) = log10({p1}) - log10({p2})."
                )
            else:
                mensagem = f"❌ ACESSO NEGADO! O valor {val} dB está incorreto. Revise o cálculo logarítmico."
        except ValueError:
            mensagem = "⚠️ Por favor, insira um valor numérico válido."

    context = {
        "p1": p1,
        "p2": p2,
        "db_exato": db_exato,
        "mensagem": mensagem,
        "sucesso": sucesso,
    }
    return render(request, "atividades/decodificador_log.html", context)


# --- FÍSICA: MOTOR TERMODINÂMICO & CARNOT ---
def termodinamica_view(request):
    # Parâmetros: Temperatura Fria (Tc em K), Temperatura Quente (Th em K), Calor Absorvido (Q em J), Trabalho (W em J)
    tc = float(request.GET.get("tc", 300))  # 300 K (~27°C)
    th = float(request.GET.get("th", 600))  # 600 K (~327°C)
    q = float(request.GET.get("q", 1000))  # Calor fornecido
    w = float(request.GET.get("w", 400))  # Trabalho realizado

    # 1ª Lei da Termodinâmica: Delta U = Q - W
    delta_u = round(q - w, 2)

    # Rendimento do Ciclo de Carnot: eta = 1 - (Tc / Th)
    if th > 0 and th > tc:
        rendimento_carnot = round((1 - (tc / th)) * 100, 2)
    else:
        rendimento_carnot = 0.0

    # Rendimento Real: eta_real = (W / Q) * 100
    rendimento_real = round((w / q) * 100, 2) if q > 0 else 0.0

    # Caso de Teste Funcional: O rendimento real não pode superar o limite de Carnot (2ª Lei)
    teste_valido = rendimento_real <= rendimento_carnot

    context = {
        "tc": tc,
        "th": th,
        "q": q,
        "w": w,
        "delta_u": delta_u,
        "rendimento_carnot": rendimento_carnot,
        "rendimento_real": rendimento_real,
        "teste_valido": teste_valido,
    }
    return render(request, "atividades/termodinamica.html", context)


# --- QUÍMICA: PARSER DE FUNÇÕES ORGÂNICAS ---
def quimica_parser_view(request):
    formula = request.POST.get("formula", "").strip()
    resultado = None

    if request.method == "POST" and formula:
        formula_upper = formula.upper()

        # Lógica de Parser / Identificação de Grupos Funcionais
        if "-OH" in formula_upper or "OH" in formula_upper:
            if "C=O" in formula_upper or "COOH" in formula_upper:
                resultado = {
                    "funcao": "Ácido Carboxílico",
                    "grupo": "Carboxila (-COOH)",
                    "tipo": "Oxigenada",
                }
            else:
                resultado = {
                    "funcao": "Álcool",
                    "grupo": "Hidroxila (-OH)",
                    "tipo": "Oxigenada",
                }
        elif "NH2" in formula_upper or "NH" in formula_upper:
            if "C=O" in formula_upper:
                resultado = {
                    "funcao": "Amida",
                    "grupo": "Carbonila + Amina (-CONH2)",
                    "tipo": "Nitrogenada",
                }
            else:
                resultado = {
                    "funcao": "Amina",
                    "grupo": "Amino (-NH2)",
                    "tipo": "Nitrogenada",
                }
        elif "C=O" in formula_upper or "CHO" in formula_upper:
            resultado = {
                "funcao": "Aldeído ou Cetona",
                "grupo": "Carbonila (C=O)",
                "tipo": "Oxigenada",
            }
        elif (
            "F" in formula_upper
            or "CL" in formula_upper
            or "BR" in formula_upper
            or "I" in formula_upper
        ):
            resultado = {
                "funcao": "Haleto Orgânico",
                "grupo": "Halogênio (F, Cl, Br, I)",
                "tipo": "Halogenada",
            }
        else:
            resultado = {
                "funcao": "Hidrocarboneto (ou estrutura simples)",
                "grupo": "Apenas C e H",
                "tipo": "Base",
            }

    return render(
        request,
        "atividades/quimica_parser.html",
        {"formula": formula, "resultado": resultado},
    )
