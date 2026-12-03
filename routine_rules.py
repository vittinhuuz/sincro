"""Regras de saúde e utilidades de horário usadas pela API.

Aqui ficam as recomendações (sono, alimentação, hidratação, treino) que servem
para: 1) avisar o usuário quando a rotina manual tem problemas; 2) guiar a IA;
3) gerar uma rotina básica quando a IA estiver indisponível.
"""
import math
import re

ATIVIDADES = {
    "sono": "Sono",
    "alimentacao": "Alimentação",
    "hidratacao": "Hidratação",
    "musculacao": "Musculação",
    "trabalho": "Trabalho",
    "estudo": "Estudo",
    "lazer": "Lazer",
    "outro": "Outro",
}

REGEX_HORA = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)$")


# ---------- utilidades de horário ----------
def hora_valida(txt):
    return isinstance(txt, str) and bool(REGEX_HORA.match(txt))


def para_min(txt):
    h, m = txt.split(":")
    return int(h) * 60 + int(m)


def para_txt(minutos):
    minutos %= 1440
    return f"{minutos // 60:02d}:{minutos % 60:02d}"


def duracao_min(inicio, fim):
    """Duração em minutos; se o fim for 'menor' que o início, passou da meia-noite."""
    d = para_min(fim) - para_min(inicio)
    return d if d > 0 else d + 1440


def intervalos(inicio, fim):
    """Converte para lista de intervalos dentro de 0..1440 (divide se cruzar meia-noite)."""
    a, b = para_min(inicio), para_min(fim)
    if b > a:
        return [(a, b)]
    return [(a, 1440), (0, b)] if b > 0 else [(a, 1440)]


def conflita(i1, f1, i2, f2):
    for a1, b1 in intervalos(i1, f1):
        for a2, b2 in intervalos(i2, f2):
            if a1 < b2 and a2 < b1:
                return True
    return False


# ---------- recomendações ----------
def faixa_sono(idade):
    """Horas de sono recomendadas (referência: National Sleep Foundation)."""
    if idade <= 13:
        return (9, 11)
    if idade <= 17:
        return (8, 10)
    if idade <= 64:
        return (7, 9)
    return (7, 8)


def meta_agua_litros(peso_kg=None):
    """~35 ml por kg de peso. Sem peso informado, usa 2 litros como referência."""
    if peso_kg and 25 <= peso_kg <= 300:
        return round(peso_kg * 0.035, 1)
    return 2.0


def resumo_recomendacoes(idade, peso_kg=None):
    smin, smax = faixa_sono(idade)
    return (
        f"- Sono: entre {smin}h e {smax}h por noite, em horários regulares.\n"
        "- Alimentação: 3 refeições principais + 1 ou 2 lanches, com intervalo de 3 a 4 horas; "
        "jantar pelo menos 2h antes de dormir.\n"
        f"- Hidratação: cerca de {meta_agua_litros(peso_kg)} litros por dia, distribuídos em lembretes "
        "ao longo do dia (a cada 2 horas, aproximadamente).\n"
        "- Musculação: 3 a 5 vezes por semana, 45 a 90 minutos, terminando ao menos 1h antes de dormir.\n"
        "- Evitar telas e atividades intensas na hora anterior ao sono."
    )


# ---------- análise de uma rotina ----------
def _minutos_de(i):
    return {m for a, b in intervalos(i["inicio"], i["fim"]) for m in range(a, b)}


def resumo_dia(itens):
    """Minutos por atividade e tempo livre (lazer + horas sem nada planejado)."""
    por, ocupado = {}, set()
    for i in itens:
        if i["atividade"] == "hidratacao":
            continue
        mins = _minutos_de(i)
        por.setdefault(i["atividade"], set()).update(mins)
        if i["atividade"] != "lazer":
            ocupado |= mins
    ordenado = sorted(por.items(), key=lambda kv: -len(kv[1]))
    return {"por_atividade": {k: len(v) for k, v in ordenado}, "livre_min": 1440 - len(ocupado)}


def _min_dormindo(ini, fim, sonos):
    total = 0
    for s in sonos:
        for desloc in (0, 1440):
            for a1, b1 in intervalos(s["inicio"], s["fim"]):
                total += max(0, min(fim, b1 + desloc) - max(ini, a1 + desloc))
    return total


PREFIXOS_GRAVES = ("Conflito de horário", "Nenhum horário de sono", "Você dorme", "Inclua ao menos 3 refeições",
                   "Programe pelo menos 5 lembretes", "Intervalo de mais de 6h")


def avisos_graves(avisos):
    """Avisos que indicam uma rotina realmente quebrada (usado para recusar respostas ruins da IA)."""
    return [a for a in avisos if a.startswith(PREFIXOS_GRAVES)]


def analisar(itens, idade, peso_kg=None):
    """Recebe a lista de itens e devolve uma lista de avisos (strings)."""
    avisos = []

    # conflitos de horário (hidratação é um lembrete rápido, então é ignorada)
    principais = [i for i in itens if i["atividade"] != "hidratacao"]
    for a in range(len(principais)):
        for b in range(a + 1, len(principais)):
            x, y = principais[a], principais[b]
            pausa = {x["atividade"], y["atividade"]} & {"alimentacao"} and {x["atividade"], y["atividade"]} & {"trabalho", "estudo"}
            if pausa:
                continue  # almoçar durante o expediente é normal
            if conflita(x["inicio"], x["fim"], y["inicio"], y["fim"]):
                avisos.append(
                    f"Conflito de horário entre {ATIVIDADES.get(x['atividade'], x['atividade'])} "
                    f"({x['inicio']}-{x['fim']}) e {ATIVIDADES.get(y['atividade'], y['atividade'])} "
                    f"({y['inicio']}-{y['fim']})."
                )

    # sono
    sonos = [i for i in itens if i["atividade"] == "sono"]
    smin, smax = faixa_sono(idade)
    if not sonos:
        avisos.append(f"Nenhum horário de sono definido. Para a sua idade, o ideal é {smin}h a {smax}h por noite.")
    else:
        total = sum(duracao_min(s["inicio"], s["fim"]) for s in sonos) / 60
        if total < smin:
            avisos.append(f"Você dorme {total:.1f}h por noite; para a sua idade o recomendado é {smin}h a {smax}h.")
        elif total > smax + 1:
            avisos.append(f"Você reserva {total:.1f}h para dormir, acima do recomendado ({smin}h a {smax}h).")

    # alimentação
    refeicoes = sorted(
        (i for i in itens if i["atividade"] == "alimentacao"), key=lambda i: para_min(i["inicio"])
    )
    if len(refeicoes) < 3:
        avisos.append("Inclua ao menos 3 refeições principais (café da manhã, almoço e jantar).")
    if len(refeicoes) >= 2:  # intervalos circulares, descontando o tempo dormindo
        for k, a in enumerate(refeicoes):
            b = refeicoes[(k + 1) % len(refeicoes)]
            ini_g, fim_g = para_min(a["fim"]), para_min(b["inicio"])
            if fim_g <= ini_g:
                fim_g += 1440
            if (fim_g - ini_g) - _min_dormindo(ini_g, fim_g, sonos) > 360:
                avisos.append(f"Intervalo de mais de 6h sem comer entre {a['fim']} e {b['inicio']}.")
    if sonos and refeicoes:
        ini_sono = para_min(sonos[0]["inicio"])
        dif = min((ini_sono - para_min(m["fim"])) % 1440 for m in refeicoes)
        if dif < 120:
            avisos.append("Evite comer menos de 2h antes de dormir (a última refeição está muito perto do sono).")

    # hidratação
    hid = [i for i in itens if i["atividade"] == "hidratacao"]
    if len(hid) < 5:
        avisos.append(
            f"Programe pelo menos 5 lembretes de água ao longo do dia (meta de ~{meta_agua_litros(peso_kg)} L)."
        )

    # carga de trabalho/estudo e tempo livre (o tema do Sincro: pobreza de tempo)
    r = resumo_dia(itens)
    obrig = sum(r["por_atividade"].get(k, 0) for k in ("trabalho", "estudo"))
    if obrig > 660:
        avisos.append(f"Trabalho e estudo somam {obrig / 60:.1f}h por dia: acima de 11h fica difícil manter sono, refeições e descanso.")
    if r["livre_min"] < 180:
        avisos.append(f"Sobram só {r['livre_min'] / 60:.1f}h livres no dia (lazer + horas sem nada planejado, que também precisam "
                      "cobrir deslocamento e tarefas de casa). Tente reduzir ou redistribuir compromissos.")

    # musculação perto do sono
    for t in (i for i in itens if i["atividade"] == "musculacao"):
        for s in sonos:
            if (para_min(s["inicio"]) - para_min(t["fim"])) % 1440 < 60:
                avisos.append("Treino terminando menos de 1h antes de dormir pode atrapalhar o sono.")
                break
    return avisos


# ---------- rotina básica (plano B quando a IA falha) ----------
_P = r"(\d{1,2})\s*(?:h|:)\s*(\d{2})?"
REGEX_FAIXA = re.compile(_P + r"\s*(?:-|–|—|às|as|até|ate|a)\s*" + _P, re.I)
REGEX_TREINO = re.compile(r"trein|muscul|academia|exerc|corr(er|ida)|esporte|atividade f|caminhada")


TIPOS_OBRIGACAO = {"trabalho": ("trabalho", "Trabalho"), "escola": ("estudo", "Escola"), "faculdade": ("estudo", "Faculdade"),
                   "curso": ("estudo", "Curso"), "outro": ("outro", "Compromisso fixo")}
_RE_TRAB = re.compile(r"trabalh|expediente|emprego|est[aá]gio|servi[cç]o")
_RE_ESTUDO = re.compile(r"escola|col[eé]gio|aula|faculdade|universidade|curso|estud")


def extrair_obrigacoes(texto):
    """Acha faixas como '8h às 12h' no texto e adivinha o tipo pela palavra próxima: [(ini, fim, tipo)]."""
    t, achados = texto or "", []
    for m in REGEX_FAIXA.finditer(t):
        h1, m1, h2, m2 = int(m[1]), int(m[2] or 0), int(m[3]), int(m[4] or 0)
        if h1 > 23 or h2 > 23 or m1 > 59 or m2 > 59:
            continue
        ini, fim = f"{h1:02d}:{m1:02d}", f"{h2:02d}:{m2:02d}"
        if ini == fim or any(a[:2] == (ini, fim) for a in achados):
            continue
        ctx = t[max(0, m.start() - 40):m.end() + 15].lower()
        pt = max((x.start() for x in _RE_TRAB.finditer(ctx)), default=-1)
        pe = max((x.start() for x in _RE_ESTUDO.finditer(ctx)), default=-1)
        achados.append((ini, fim, "outro" if pt == pe == -1 else ("trabalho" if pt > pe else "estudo")))
    return achados[:6]


def extrair_compromissos(texto):
    return [(a, b) for a, b, _ in extrair_obrigacoes(texto)]


def _eh_estudo(idade, texto):
    t = (texto or "").lower()
    if idade <= 17:
        return True
    return bool(re.search(r"escola|faculdade|aula|col[eé]gio|universidade|estud", t)) and "trabalh" not in t


def _livre(i, f, listas):
    return all(f <= x or i >= y for lista in listas for x, y in lista)


def montar_rotina_basica(idade, acorda, dorme, trab_ini=None, trab_fim=None, texto="", compromissos="", peso=None,
                         obrigacoes=None, rotina_atual=""):
    """Monta uma rotina saudável por regras (sem IA). Devolve (itens, notas).

    Tudo é calculado em minutos a partir da hora de acordar, então funciona para qualquer horário
    (inclusive turno da noite): refeições a cada 3-4,5h acordado, treino fora do trabalho e longe
    do sono, água conforme o peso e um bloco de lazer.
    """
    t = (texto or "").lower()
    a = para_min(acorda)
    S = (para_min(dorme) - a) % 1440 or 1440          # minuto (relativo) em que começa o sono
    smin = faixa_sono(idade)[0]
    notas, itens, obrig, blq = [], [], [], []
    rel = lambda hhmm: (para_min(hhmm) - a) % 1440

    def fixo(ini, fim, ativ, desc, lista):
        i = rel(ini)
        lista.append((i, min(i + duracao_min(ini, fim), 1440)))
        itens.append({"atividade": ativ, "inicio": ini, "fim": fim, "descricao": desc})

    # atividades obrigatórias, em ordem de confiança: campos estruturados > expediente antigo > texto livre
    estudo = _eh_estudo(idade, texto)
    cand = [(o["inicio"], o["fim"]) + TIPOS_OBRIGACAO[o["tipo"]] for o in (obrigacoes or [])]
    if trab_ini and trab_fim and trab_ini != trab_fim:
        cand.append((trab_ini, trab_fim) + (("estudo", "Aulas") if estudo else ("trabalho", "Trabalho")))
    padrao = {"trabalho": ("trabalho", "Trabalho"), "estudo": ("estudo", "Aulas"), "outro": ("outro", "Compromisso fixo")}
    cand += [(a, b) + padrao[k] for a, b, k in extrair_obrigacoes(rotina_atual) if k != "outro"]
    cand += [(a, b) + padrao[k] for a, b, k in extrair_obrigacoes(compromissos)]
    usados, lidos = [], []
    for ini, fim, ativ, desc in cand:
        if any(conflita(ini, fim, u0, u1) for u0, u1 in usados):
            continue  # já coberto por outro bloco
        usados.append((ini, fim))
        fixo(ini, fim, ativ, desc, blq if ativ == "outro" else obrig)
        lidos.append(f"{desc} {ini}–{fim}")
    if lidos:
        notas.append("Atividades obrigatórias consideradas: " + ", ".join(lidos) + ".")
    else:
        notas.append("Não identifiquei trabalho ou escola. Se você tem horários fixos, informe-os em “Atividades obrigatórias”.")

    # sono: se for curto demais para a idade, antecipa a hora de dormir (quando os horários fixos deixam)
    if 1440 - S < smin * 60:
        novo = (1440 - smin * 60) // 15 * 15
        if _livre(novo, S, [obrig, blq]):
            notas.append(f"Antecipei a hora de dormir para {para_txt(a + novo)} para você dormir {smin}h, o mínimo recomendado para a sua idade.")
            S = novo
        else:
            notas.append(f"Não foi possível garantir {smin}h de sono por causa dos seus horários fixos; vale rever algum deles.")
    itens.append({"atividade": "sono", "inicio": para_txt(a + S), "fim": acorda, "descricao": "Sono reparador em horário regular"})

    # refeições: café logo após acordar, jantar 3h antes de dormir, o resto distribuído no meio
    classico = 300 <= a <= 600
    nomes = ["Almoço", "Lanche da tarde", "Lanche"] if classico else ["Refeição principal", "Lanche", "Lanche"]
    cafe_fim, j = 50, max(S - 180, 120)
    span, n = j - cafe_fim, 1
    while n < 4 and (span - 35 * n) / (n + 1) > 270:
        n += 1
    fracoes = {1: [0.5], 2: [0.36, 0.70], 3: [0.25, 0.5, 0.75], 4: [0.2, 0.4, 0.6, 0.8]}[n]
    durs = [45] + [20] * (n - 1)
    refs = [(20, 30, "Café da manhã" if classico else "Primeira refeição do dia")]
    refs += [(cafe_fim + f * span, d, nm) for f, d, nm in zip(fracoes, durs, nomes)]
    refs.append((j, 40, "Jantar leve (2h+ antes de dormir)" if classico else "Última refeição, leve (2h+ antes de dormir)"))
    colocadas = []
    for ini, dur, nome in refs:
        pos, achou = round(ini / 5) * 5, False
        for listas in ([blq, obrig], [blq]):  # 1º tenta comer FORA do expediente/aula; se não der, dentro (pausa)
            for d in (0, 15, -15, 30, -30, 45, -45, 60, -60, 90, -90):
                p = round((ini + d) / 5) * 5
                if p >= 0 and p + dur <= S - 125 and _livre(p, p + dur, listas) and all(p + dur <= x or p >= y for x, y in colocadas):
                    pos, achou = p, True
                    break
            if achou:
                break
        colocadas.append((pos, pos + dur))
        itens.append({"atividade": "alimentacao", "inicio": para_txt(a + pos), "fim": para_txt(a + pos + dur), "descricao": nome})

    # atividade física: 60 min se pediu treino, senão 30 min leves; fora do trabalho e a 2h+ do sono
    quer = bool(REGEX_TREINO.search(t))
    dur_t = 60 if quer else 30
    desc_t = ("Atividade física (esporte, jogo ou caminhada)" if idade <= 17 else
              "Treino de musculação ou outro exercício (3 a 5x por semana)" if quer else "Atividade física leve (caminhada ou alongamento)")
    folga = [(x - 20, y + 30) for x, y in obrig]       # tempo de deslocar/tomar banho
    alvo = min(660, max(0, S - 300))
    treino = None
    for p in sorted(range(60, S - 120 - dur_t + 1, 15), key=lambda x: abs(x - alvo)):
        if _livre(p, p + dur_t, [blq, folga]) and all(p + dur_t <= x or p >= y + 45 for x, y in colocadas):
            treino = (p, p + dur_t)
            break
    if treino:
        colocadas.append(treino)
        itens.append({"atividade": "musculacao", "inicio": para_txt(a + treino[0]), "fim": para_txt(a + treino[1]), "descricao": desc_t})
    else:
        notas.append("Não encontrei espaço no dia para atividade física; tente encaixar 30 minutos num dia mais livre.")

    # lazer: no maior espaço livre mais tarde do dia, terminando 1h antes de dormir
    limite, cur, livres = S - 60, 0, []
    for x, y in sorted(blq + obrig + colocadas):
        if x > cur:
            livres.append((cur, min(x, limite)))
        cur = max(cur, y)
    if cur < limite:
        livres.append((cur, limite))
    livres = [(p, q) for p, q in livres if q - p >= 45]
    if livres:
        p0, q0 = max(livres, key=lambda v: v[1])
        dur_l = min(90, q0 - p0)
        ini_l = max(p0, (q0 - dur_l) // 5 * 5)
        itens.append({"atividade": "lazer", "inicio": para_txt(a + ini_l), "fim": para_txt(a + ini_l + dur_l),
                      "descricao": "Tempo livre: descanso, hobby ou família"})
    else:
        notas.append("O dia não deixou um espaço de lazer de pelo menos 45 minutos.")

    # água: meta por peso, em copos de ~250 ml distribuídos até 1h antes de dormir
    meta = meta_agua_litros(peso)
    qtd = min(14, max(6, math.ceil(meta / 0.25)))
    ml = int(round(meta * 1000 / qtd / 50) * 50)
    for k in range(qtd):
        p = round(k * (S - 60) / qtd / 5) * 5
        itens.append({"atividade": "hidratacao", "inicio": para_txt(a + p), "fim": para_txt(a + p + 5), "descricao": f"Beber água (~{ml} ml)"})
    notas.insert(0, f"Meta de água: cerca de {meta} L por dia, em {qtd} lembretes de ~{ml} ml.")

    itens.sort(key=lambda it: (para_min(it["inicio"]) - a) % 1440)
    return itens, notas


def gerar_rotina_basica(idade, acorda, dorme, trabalho_ini=None, trabalho_fim=None, quer_treinar=True):
    """Compatibilidade: só os itens da rotina básica."""
    return montar_rotina_basica(idade, acorda, dorme, trabalho_ini, trabalho_fim, "treinar" if quer_treinar else "")[0]


# ---------- modelos prontos (rotina manual com 1 clique) ----------
def _it(a, i, f, d=""):
    return {"atividade": a, "inicio": i, "fim": f, "descricao": d}


_AGUA = [_it("hidratacao", h, para_txt(para_min(h) + 5), "Beber um copo de água") for h in ("09:30", "11:00", "15:00", "17:00", "21:00")]

MODELOS = [
    {"id": "equilibrada", "nome": "Dia equilibrado", "emoji": "⚖️",
     "descricao": "Sono, refeições, trabalho e lazer em equilíbrio.",
     "titulo": "Dia equilibrado",
     "itens": [_it("sono", "23:00", "07:00", "Sono reparador"), _it("alimentacao", "07:30", "08:00", "Café da manhã"),
               _it("trabalho", "09:00", "17:00", "Expediente"), _it("alimentacao", "12:30", "13:15", "Almoço"),
               _it("alimentacao", "16:00", "16:20", "Lanche da tarde"), _it("musculacao", "18:00", "19:00", "Treino"),
               _it("alimentacao", "20:00", "20:40", "Jantar"), _it("lazer", "21:00", "22:30", "Tempo livre")] + _AGUA},
    {"id": "treino", "nome": "Foco em treino", "emoji": "🏋️",
     "descricao": "Treino pela manhã e refeições pensadas para a recuperação.",
     "titulo": "Foco em treino",
     "itens": [_it("sono", "22:30", "06:30", "Sono reparador"), _it("alimentacao", "06:40", "07:00", "Lanche pré-treino"),
               _it("musculacao", "07:00", "08:15", "Treino"), _it("alimentacao", "08:30", "09:00", "Café da manhã"),
               _it("trabalho", "09:30", "17:30", "Expediente"), _it("alimentacao", "12:30", "13:15", "Almoço"),
               _it("alimentacao", "16:00", "16:20", "Lanche da tarde"), _it("alimentacao", "19:30", "20:15", "Jantar"),
               _it("lazer", "20:30", "22:00", "Descanso")] + _AGUA},
    {"id": "estudante", "nome": "Estudante", "emoji": "📚",
     "descricao": "Aulas pela manhã, estudo à tarde e pausas para respirar.",
     "titulo": "Rotina de estudante",
     "itens": [_it("sono", "22:30", "06:30", "Sono reparador"), _it("alimentacao", "06:45", "07:15", "Café da manhã"),
               _it("estudo", "07:30", "12:00", "Aulas"), _it("alimentacao", "12:15", "13:00", "Almoço"),
               _it("estudo", "14:00", "16:30", "Estudo e tarefas"), _it("alimentacao", "16:30", "16:50", "Lanche"),
               _it("musculacao", "17:00", "18:00", "Atividade física"),
               _it("alimentacao", "19:30", "20:15", "Jantar"), _it("estudo", "20:30", "21:30", "Revisão"),
               _it("lazer", "21:30", "22:30", "Tempo livre")] + _AGUA},
    {"id": "trabalho-noite", "nome": "Trabalho + faculdade à noite", "emoji": "🌙",
     "descricao": "Para quem trabalha de dia e estuda à noite.",
     "titulo": "Trabalho e faculdade",
     "itens": [_it("sono", "23:00", "06:30", "Sono reparador"), _it("alimentacao", "06:45", "07:15", "Café da manhã"),
               _it("trabalho", "08:00", "16:00", "Expediente"), _it("alimentacao", "12:00", "12:50", "Almoço"),
               _it("alimentacao", "16:15", "16:45", "Lanche"), _it("alimentacao", "17:30", "18:10", "Jantar"),
               _it("estudo", "19:00", "22:00", "Aulas"), _it("lazer", "22:00", "22:45", "Descompressão")] + _AGUA},
    {"id": "descanso", "nome": "Fim de semana de descanso", "emoji": "🌿",
     "descricao": "Mais sono, lazer e uma atividade leve.",
     "titulo": "Fim de semana de descanso",
     "itens": [_it("sono", "00:00", "08:30", "Dormir sem pressa"), _it("alimentacao", "09:00", "09:45", "Café da manhã"),
               _it("musculacao", "10:30", "11:30", "Atividade leve"), _it("alimentacao", "13:00", "14:00", "Almoço"),
               _it("lazer", "15:00", "18:00", "Lazer"), _it("alimentacao", "20:00", "21:00", "Jantar"),
               _it("lazer", "21:30", "23:30", "Descanso")] + _AGUA},
]
