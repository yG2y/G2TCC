#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera a apresentacao de defesa do TCC II (Beamer, 16:9) a partir das estatisticas
descritivas da etapa 6 do pipeline oficial.

Entrada : pipeline_oficial_tcc/06_tabelas_artigo/estatisticas_descritivas.json
Saida   : Divulgacao/Apresentacao/tcc2/apresentacao.tex

Compilacao (a partir da raiz do repositorio):
    python Divulgacao/Apresentacao/tcc2/gerar_apresentacao.py
    tectonic -X compile Divulgacao/Apresentacao/tcc2/apresentacao.tex -o Divulgacao/Apresentacao

As tabelas e os graficos de resultados sao escritos a partir do JSON, de modo que os
numeros dos slides sejam sempre os mesmos do artigo. Os numeros de selecao (funil) e de
caracterizacao vem da Tabela 1 e da Tabela 2 do artigo.
"""
from __future__ import annotations

import json
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
ESTATISTICAS = RAIZ / "pipeline_oficial_tcc/06_tabelas_artigo/estatisticas_descritivas.json"

METRICAS = [
    ("avg_cbo", "CBO"), ("avg_rfc", "RFC"), ("avg_wmc", "WMC"), ("avg_loc_method", "LOC/método"),
    ("avg_dit", "DIT"), ("avg_noc", "NOC"), ("avg_lcom", "LCOM*"),
]
DESTAQUE = {"avg_cbo", "avg_rfc"}


def dec(x: float, casas: int = 3) -> str:
    return f"{x:.{casas}f}".replace(".", ",")


def sinal(x: float) -> str:
    return ("+" if x >= 0 else "−") + dec(abs(x))


def inteiro(x: float) -> str:
    return f"{int(round(x)):,}".replace(",", ".")


def tabela_evolucao(est: dict, eras: list[str]) -> str:
    """Media por era e diferenca entre a ultima e a primeira era (media e mediana)."""
    a, b = eras[0], eras[-1]
    cab = " & ".join(rf"\textbf{{{e}}}" for e in eras)
    linhas = [
        rf"\begin{{tabular}}{{l{'r' * len(eras)}@{{\hspace{{5mm}}}}rr}}",
        r"\toprule",
        rf" & \multicolumn{{{len(eras)}}}{{c}}{{\textbf{{Média por era}}}} & \multicolumn{{2}}{{c}}{{\textbf{{{b} − {a}}}}} \\",
        rf"\cmidrule(lr){{2-{len(eras) + 1}}}\cmidrule(l){{{len(eras) + 2}-{len(eras) + 3}}}",
        rf"\textbf{{Métrica}} & {cab} & \textbf{{Média}} & \textbf{{Mediana}} \\",
        r"\midrule",
    ]
    for chave, nome in METRICAS:
        m = est[chave]
        celulas = [dec(m[e]["media"]) for e in eras]
        celulas += [sinal(m[b]["media"] - m[a]["media"]), sinal(m[b]["mediana"] - m[a]["mediana"])]
        if chave in DESTAQUE:
            linha = rf"\rowcolor{{brand!14}}\textbf{{{nome}}} & " + " & ".join(rf"\textbf{{{c}}}" for c in celulas)
        else:
            linha = f"{nome} & " + " & ".join(celulas)
        linhas.append(linha + r" \\")
    linhas += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(linhas)


def tabela_ia_e4(com: dict, sem: dict) -> str:
    linhas = [
        r"\begin{tabular}{lrr@{\hspace{5mm}}rr}",
        r"\toprule",
        r" & \multicolumn{2}{c}{\textbf{Média}} & \multicolumn{2}{c}{\textbf{Mediana}} \\",
        r"\cmidrule(lr){2-3}\cmidrule(l){4-5}",
        r"\textbf{Métrica} & \textbf{Com IA} & \textbf{Sem IA} & \textbf{Com IA} & \textbf{Sem IA} \\",
        r"\midrule",
    ]
    for chave, nome in METRICAS:
        c = [dec(com[chave]["E4"]["media"]), dec(sem[chave]["E4"]["media"]),
             dec(com[chave]["E4"]["mediana"]), dec(sem[chave]["E4"]["mediana"])]
        if chave in DESTAQUE or chave == "avg_wmc":
            linha = rf"\rowcolor{{ia!14}}\textbf{{{nome}}} & " + " & ".join(rf"\textbf{{{x}}}" for x in c)
        else:
            linha = f"{nome} & " + " & ".join(c)
        linhas.append(linha + r" \\")
    linhas += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(linhas)


def tabela_porte(grupos: list[tuple[str, dict, list[str]]], eras: list[str]) -> str:
    """Mediana por era e media/maximo em E4 de arquivos Java e LOC."""
    cab = " & ".join(rf"\textbf{{{e}}}" for e in eras)
    linhas = [
        rf"\begin{{tabular}}{{ll{'r' * len(eras)}@{{\hspace{{5mm}}}}rr}}",
        r"\toprule",
        rf" & & \multicolumn{{{len(eras)}}}{{c}}{{\textbf{{Mediana por era}}}} & \multicolumn{{2}}{{c}}{{\textbf{{Em E4}}}} \\",
        rf"\cmidrule(lr){{3-{len(eras) + 2}}}\cmidrule(l){{{len(eras) + 3}-{len(eras) + 4}}}",
        rf"\textbf{{Grupo}} & \textbf{{Medida}} & {cab} & \textbf{{Média}} & \textbf{{Máximo}} \\",
        r"\midrule",
    ]
    for i, (rotulo, est, eras_grupo) in enumerate(grupos):
        for chave, nome in (("java_files", "Arquivos Java"), ("total_loc", "LOC")):
            m = est[chave]
            celulas = [inteiro(m[e]["mediana"]) if e in eras_grupo else "--" for e in eras]
            celulas += [inteiro(m["E4"]["media"]), inteiro(m["E4"]["max"])]
            primeiro = rotulo if chave == "java_files" else ""
            linhas.append(f"{primeiro} & {nome} & " + " & ".join(celulas) + r" \\")
        if i < len(grupos) - 1:
            linhas.append(r"\addlinespace")
    linhas += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(linhas)


def tabela_trajetoria_ia(com: dict, sem: dict) -> str:
    linhas = [
        r"\begin{tabular}{llrrr@{\hspace{4mm}}rr}",
        r"\toprule",
        r" & & \multicolumn{3}{c}{\textbf{Média por era}} & \multicolumn{2}{c}{\textbf{Variação}} \\",
        r"\cmidrule(lr){3-5}\cmidrule(l){6-7}",
        r"\textbf{Métrica} & \textbf{Grupo} & \textbf{E2} & \textbf{E3} & \textbf{E4} & \textbf{E3 − E2} & \textbf{E4 − E3} \\",
        r"\midrule",
    ]
    for chave, nome in METRICAS[:3]:
        for rotulo, est in (("Com IA", com), ("Sem IA", sem)):
            m = est[chave]
            celulas = [dec(m[e]["media"]) for e in ("E2", "E3", "E4")]
            celulas += [sinal(m["E3"]["media"] - m["E2"]["media"]), sinal(m["E4"]["media"] - m["E3"]["media"])]
            primeiro = rf"\textbf{{{nome}}}" if rotulo == "Com IA" else ""
            linhas.append(f"{primeiro} & {rotulo} & " + " & ".join(celulas) + r" \\")
        if chave != "avg_wmc":
            linhas.append(r"\addlinespace")
    linhas += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(linhas)


def caixa(m: dict, pos: float, cor: str, largura: float) -> str:
    return (
        rf"\addplot+[ink, solid, line width=0.45pt, fill={cor}, mark=none, boxplot/draw position={pos:g}, "
        rf"boxplot/box extend={largura:g}, boxplot prepared={{lower whisker={m['haste_inf']:.4f}, "
        rf"lower quartile={m['q1']:.4f}, median={m['mediana']:.4f}, upper quartile={m['q3']:.4f}, "
        rf"upper whisker={m['haste_sup']:.4f}}}] coordinates {{}};" "\n"
        rf"\addplot[only marks, mark=*, mark size=1.1pt, ink] coordinates {{({pos:g},{m['media']:.4f})}};"
    )


def boxplots(series: list[tuple[dict, str, float]], eras: list[str], metricas: list[tuple[str, str]],
             colunas: int, largura_cm: float, altura_cm: float, extensao: float) -> str:
    """Grade de boxplots por era; `series` traz (estatisticas, cor, deslocamento)."""
    linhas_grade = -(-len(metricas) // colunas)
    ticks = ",".join(str(i + 1) for i in range(len(eras)))
    out = [
        r"\begin{tikzpicture}",
        rf"\begin{{groupplot}}[group style={{group size={colunas} by {linhas_grade}, horizontal sep=1.05cm, vertical sep=1.0cm}},",
        rf"  width={largura_cm:g}cm, height={altura_cm:g}cm, boxplot/draw direction=y,",
        rf"  xmin=0.4, xmax={len(eras) + 0.6:g}, xtick={{{ticks}}}, xticklabels={{{','.join(eras)}}},",
        r"  tick label style={font=\fontsize{6.5}{8}\selectfont, text=ink}, axis line style={mute}, tick style={mute},",
        r"  title style={font=\fontsize{8}{9}\selectfont\bfseries, text=ink, yshift=-4pt},",
        r"  yticklabel={\pgfmathprintnumber[assume math mode=true, use comma]{\tick}}, ymajorgrids, grid style={black!10}]",
    ]
    for chave, nome in metricas:
        out.append(rf"\nextgroupplot[title={{{nome}}}]")
        for est, cor, desloc in series:
            for i, era in enumerate(eras):
                if era in est[chave]:
                    out.append(caixa(est[chave][era], i + 1 + desloc, cor, extensao))
    out += [r"\end{groupplot}", r"\end{tikzpicture}"]
    return "\n".join(out)


def linhas_cbo(com: dict, sem: dict) -> str:
    def coords(est):
        return " ".join(f"({i + 1},{est['avg_cbo'][e]['media']:.4f})" for i, e in enumerate(("E2", "E3", "E4")))

    def rotulos(est, cor, ancoras):
        return "\n".join(
            rf"\node[font=\fontsize{{7}}{{8}}\selectfont, text={cor}, anchor={anc}, inner sep=2.5pt] at (axis cs:{i + 1},{est['avg_cbo'][e]['media']:.4f}) {{{dec(est['avg_cbo'][e]['media'])}}};"
            for i, (e, anc) in enumerate(zip(("E2", "E3", "E4"), ancoras)))

    return "\n".join([
        r"\begin{tikzpicture}",
        r"\begin{axis}[width=6.0cm, height=4.25cm, xmin=0.7, xmax=3.3, ymin=5.2, ymax=6.3,",
        r"  xtick={1,2,3}, xticklabels={E2,E3,E4}, ytick={5.2,5.6,6.0},",
        r"  tick label style={font=\fontsize{7}{8}\selectfont, text=ink}, axis line style={mute}, tick style={mute},",
        r"  yticklabel={\pgfmathprintnumber[assume math mode=true, use comma, fixed, precision=1]{\tick}}, ymajorgrids, grid style={black!10}, clip=false,",
        r"  title={CBO médio por era}, title style={font=\fontsize{8}{9}\selectfont\bfseries, text=ink}]",
        rf"\addplot[ia, line width=1.3pt, mark=*, mark size=1.6pt] coordinates {{{coords(com)}}};",
        rf"\addplot[semia, line width=1.3pt, mark=*, mark size=1.6pt] coordinates {{{coords(sem)}}};",
        rotulos(com, "ia", ("north", "south", "south")),
        rotulos(sem, "semia", ("south", "north", "north")),
        r"\end{axis}",
        r"\end{tikzpicture}",
    ])


def main() -> None:
    d = json.loads(ESTATISTICAS.read_text(encoding="utf-8"))
    pio, pri, com, sem = d["pioneiro"], d["principal"], d["com_ia"], d["sem_ia"]
    n, sinais = d["n"], d["vestigios_ia_e4"]
    eras4, eras3 = ["E1", "E2", "E3", "E4"], ["E2", "E3", "E4"]
    quatro = [METRICAS[0], METRICAS[1], METRICAS[2], METRICAS[6]]

    trocas = {
        "%%TAB_PIONEIRO%%": tabela_evolucao(pio, eras4),
        "%%TAB_PRINCIPAL%%": tabela_evolucao(pri, eras3),
        "%%BOX_PIONEIRO%%": boxplots([(pio, "serie!55", 0)], eras4, METRICAS, 4, 4.05, 3.55, 0.55),
        "%%BOX_PRINCIPAL%%": boxplots([(pri, "serie!55", 0)], eras3, METRICAS, 4, 4.05, 3.55, 0.5),
        "%%TAB_PORTE%%": tabela_porte([(f"Pioneiro ({n['Pioneiro']})", pio, eras4),
                                       (f"Principal ({n['Principal']})", pri, eras3)], eras4),
        "%%TAB_IA_E4%%": tabela_ia_e4(com, sem),
        "%%BOX_IA%%": boxplots([(com, "ia!60", -0.2), (sem, "semia!35", 0.2)], eras4, quatro, 4, 4.05, 5.2, 0.3),
        "%%TAB_TRAJETORIA_IA%%": tabela_trajetoria_ia(com, sem),
        "%%LINHAS_CBO%%": linhas_cbo(com, sem),
        "%%TAB_PORTE_IA%%": tabela_porte([(f"Com IA ({n['Com IA']})", com, eras4),
                                          (f"Sem IA ({n['Sem IA']})", sem, eras4)], eras4),
        "%%N_COAUTORIA%%": str(sinais["coauthor"]), "%%N_ARQUIVO%%": str(sinais["file"]),
        "%%N_GITIGNORE%%": str(sinais["gitignore"]), "%%N_AUTOR%%": str(sinais["author_identity"]),
    }
    tex = (AQUI / "modelo.tex").read_text(encoding="utf-8")
    for marca, valor in trocas.items():
        assert marca in tex, marca
        tex = tex.replace(marca, valor)
    assert "%%" not in tex, "marcador sem substituicao"
    (AQUI / "apresentacao.tex").write_text(tex, encoding="utf-8")
    print(f"[+] {AQUI / 'apresentacao.tex'}")


if __name__ == "__main__":
    main()
