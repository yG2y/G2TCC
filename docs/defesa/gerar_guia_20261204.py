#!/usr/bin/env python3
"""Gera somente o guia de estudo; não modifica o artigo, os dados ou os instrumentos."""
from pathlib import Path
import csv
import hashlib
import json
import statistics

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'output/pdf/Guia_defesa_TCC_20261204.pdf'
FONT_DIR = Path('/System/Library/Fonts/Supplemental')
for name, file in [('Study', 'Arial.ttf'), ('Study-Bold', 'Arial Bold.ttf'), ('Study-Italic', 'Arial Italic.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(FONT_DIR / file)))
pdfmetrics.registerFontFamily('Study', normal='Study', bold='Study-Bold', italic='Study-Italic', boldItalic='Study-Bold')

NAVY = colors.HexColor('#15354b')
TEAL = colors.HexColor('#06776f')
INK = colors.HexColor('#243441')
MUTED = colors.HexColor('#586674')
PALE = colors.HexColor('#eaf5f3')
LINE = colors.HexColor('#cfdbdf')
WIDTH = A4[0] - 96
STYLES = {
    'body': ParagraphStyle('body', fontName='Study', fontSize=10.6, leading=15.1, textColor=INK, spaceAfter=8),
    'small': ParagraphStyle('small', fontName='Study', fontSize=9.2, leading=12.6, textColor=MUTED, spaceAfter=7),
    'table': ParagraphStyle('table', fontName='Study', fontSize=9.4, leading=12.8, textColor=INK),
    'head': ParagraphStyle('head', fontName='Study-Bold', fontSize=22, leading=27, textColor=NAVY, spaceAfter=14),
    'sub': ParagraphStyle('sub', fontName='Study-Bold', fontSize=12.3, leading=16, textColor=TEAL, spaceBefore=7, spaceAfter=6),
    'tag': ParagraphStyle('tag', fontName='Study-Bold', fontSize=9, leading=12, textColor=TEAL, spaceAfter=8),
    'quote': ParagraphStyle('quote', fontName='Study', fontSize=11.1, leading=16.3, textColor=NAVY),
}
story = []
page_titles = []


def p(text, style='body'):
    story.append(Paragraph(text, STYLES[style]))


def h(text):
    p(text, 'sub')


def box(title, text):
    table = Table([[Paragraph('<b>' + title + '</b><br/>' + text, STYLES['quote'])]], colWidths=[WIDTH])
    table.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), PALE), ('BOX', (0, 0), (-1, -1), .6, LINE),
                               ('LEFTPADDING', (0, 0), (-1, -1), 12), ('RIGHTPADDING', (0, 0), (-1, -1), 12),
                               ('TOPPADDING', (0, 0), (-1, -1), 10), ('BOTTOMPADDING', (0, 0), (-1, -1), 10)]))
    story.extend([table, Spacer(1, 10)])


def table(headers, rows, widths=None):
    data = [[Paragraph('<b>' + str(c) + '</b>', STYLES['table']) for c in headers]]
    data += [[Paragraph(str(c), STYLES['table']) for c in row] for row in rows]
    t = Table(data, colWidths=[WIDTH * w for w in widths] if widths else [WIDTH / len(headers)] * len(headers), repeatRows=1, hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), PALE), ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                          ('LINEBELOW', (0, 0), (-1, 0), .9, TEAL), ('LINEBELOW', (0, -1), (-1, -1), .6, LINE),
                          ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f6f8fa')]),
                          ('LEFTPADDING', (0, 0), (-1, -1), 7), ('RIGHTPADDING', (0, 0), (-1, -1), 7),
                          ('TOPPADDING', (0, 0), (-1, -1), 6), ('BOTTOMPADDING', (0, 0), (-1, -1), 6)]))
    story.extend([t, Spacer(1, 10)])


def page(title, source):
    if page_titles:
        story.append(PageBreak())
    page_titles.append(title)
    p(f'GUIA DE DEFESA / {len(page_titles):02d}', 'tag')
    p(title, 'head')
    p(source, 'small')


def qa(question, answer):
    story.append(KeepTogether([Paragraph(question, STYLES['sub']), Paragraph(answer, STYLES['body'])]))


def fmt(value):
    return f'{value:.3f}'.replace('.', ',')


def signed(value):
    return ('+' if value >= 0 else '-') + fmt(abs(value))


def read(path):
    with (ROOT / path).open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


valid = read('pipeline_oficial_tcc/04_extracao_ck/repositorios_validos.csv')
measurements = read('pipeline_oficial_tcc/04_extracao_ck/measurements_validos.csv')
by_key = {(r['repository_id'], r['era']): r for r in measurements}
assert len(valid) == 537 and len(measurements) == len(by_key) == 1631
pioneer = [r['repository_id'] for r in valid if r['created_at'] < '2014-01-01T00:00:00Z']
main = [r['repository_id'] for r in valid if r['created_at'] >= '2014-01-01T00:00:00Z']
positive = [r['repository_id'] for r in valid if r['ia_status_e4'] == 'com_evidencia']
negative = [r['repository_id'] for r in valid if r['ia_status_e4'] == 'sem_evidencia_detectada']
assert (len(pioneer), len(main), len(positive), len(negative)) == (20, 517, 88, 449)
metrics = [('avg_cbo', 'CBO'), ('avg_rfc', 'RFC'), ('avg_wmc', 'WMC'), ('avg_loc_method', 'LOC/método'),
           ('avg_dit', 'DIT'), ('avg_noc', 'NOC'), ('avg_lcom', 'LCOM*')]
mean = lambda ids, era, key: statistics.mean(float(by_key[rid, era][key]) for rid in ids)

EST = json.loads((ROOT / 'pipeline_oficial_tcc/06_tabelas_artigo/estatisticas_descritivas.json').read_text(encoding='utf-8'))


def val(grupo, medida, era, estat='media'):
    return EST[grupo][medida][era][estat]


def inteiro(value):
    return f'{round(value):,}'.replace(',', '.')


def dif(grupo, medida, a, b, estat='media'):
    return signed(val(grupo, medida, b, estat) - val(grupo, medida, a, estat))


page('Entenda a história que vocês vão defender', 'Gabriel Ferreira e Guilherme Augusto | Preparação para 13 a 15 minutos | 04/12/2026')
p('<b>Artigo-base:</b> Evolução da Qualidade Estrutural de Projetos Spring Boot: uma análise longitudinal. Versão final de <b>22/11/2026</b>, revisada após as três rodadas de anotações do orientador; o corpo tem 15 páginas (output/pdf/Article.pdf). <b>Slides:</b> Divulgacao/Apresentacao/Apresentacao_TCC_II.pdf, com 21 slides e 4 de apoio.')
box('A mensagem central, em linguagem simples',
    'Acompanhamos versões históricas dos mesmos projetos Spring Boot. Ao longo das eras, as classes passaram a depender mais umas das outras (CBO e RFC subiram), sem que a complexidade e a falta de coesão aumentassem na média. Na era mais recente, os projetos com vestígios de IA são mais acoplados, mas também são maiores e já eram mais acoplados antes; por isso não atribuímos a diferença à IA.')
table(['Decore estes números', 'O que significam'], [
    ['95.894 → 785 → 634 → 537', 'Coletados → após a filtragem → aprovados na curadoria → com medição em todas as eras.'],
    ['20 + 517 = 537', 'Grupo pioneiro (criado de 2009 a 2013, quatro eras) e grupo principal (2014 a 2017, três eras).'],
    ['80 + 1.551 = 1.631', 'Snapshots: versões do código medidas, não projetos diferentes.'],
    ['88 + 449 = 537', 'Com IA e sem IA na era E4.'],
    [f"CBO {fmt(val('pioneiro','avg_cbo','E1'))} → {fmt(val('pioneiro','avg_cbo','E4'))} e {fmt(val('principal','avg_cbo','E2'))} → {fmt(val('principal','avg_cbo','E4'))}", 'Acoplamento médio na primeira e na última era de cada grupo.'],
    [f"CBO {fmt(val('com_ia','avg_cbo','E4'))} contra {fmt(val('sem_ia','avg_cbo','E4'))}", 'Com IA contra sem IA, em E4.'],
], [.40, .60])
h('O que mudou em relação ao guia de 22/11')
p('Os objetivos específicos foram reescritos: (i) mensurar a qualidade, (ii) caracterizar a evolução e (iii) comparar com e sem IA. A Seção 5.4, que resume os resultados por objetivo, voltou ao artigo. A Tabela 1 virou um funil com as colunas Removidos e Restaram, e a curadoria ocupa uma única linha. A Seção 2 ganhou as subseções 2.1 (qualidade interna) e 2.2 (métricas CK). Este guia traz o roteiro falado dos 21 slides, e nenhum número de resultado mudou.')
p('<b>Não use números antigos:</b> painéis de 470, 527 e 554 repositórios e os 540 candidatos pertencem a versões anteriores.', 'small')

page('Pergunta, objetivo geral e objetivos específicos', 'Base: artigo, Introdução, pp. 2-3.')
h('A questão do estudo')
p('Como a qualidade estrutural de projetos Spring Boot evoluiu ao longo dos anos?')
h('Objetivo geral')
p('Avaliar a evolução da qualidade estrutural de projetos Spring Boot por meio de métricas CK, comparando projetos com e sem evidências de uso de IA.')
h('Objetivos específicos')
table(['Objetivo', 'Onde é respondido'], [
    ['(i) Mensurar a qualidade dos códigos de repositórios ao longo de diferentes eras.', 'Seção 5.2, Tabelas 3 e 5 e Figuras 2 e 3.'],
    ['(ii) Caracterizar a evolução desses repositórios em cada era.', 'Seção 5.2, Tabelas 4 e 6 (comparação entre eras) e Tabela 7 (tamanho do código).'],
    ['(iii) Comparar repositórios com e sem evidências de uso de IA.', 'Seção 5.3, Tabelas 8 a 11 e Figura 4.'],
], [.55, .45])
p('A Seção 5.4 (p. 14) retoma os três objetivos e o objetivo geral, um parágrafo para cada. O slide 18 é o resumo dessa seção: use-o como fechamento dos resultados.')
h('Por que o estudo importa')
p('Estudos que comparam projetos diferentes em um único momento não separam a evolução de um sistema das diferenças entre os sistemas comparados. Aqui, os mesmos repositórios são medidos em várias eras. Além disso, o perfil estrutural dos projetos que registraram uso de IA ainda é pouco descrito em repositórios completos e antigos.')
box('Se perguntarem por que a IA saiu do título e da pergunta',
    'A evolução ao longo das eras é o eixo do trabalho. A comparação entre projetos com e sem IA continua no objetivo geral e no objetivo (iii), como análise da era mais recente, e é apresentada sem atribuição de causa.')

page('As seis etapas do método', 'Base: artigo, Seção 4 e Figura 1, pp. 5-8. Os nomes das etapas são os da figura.')
table(['Etapa', 'O que foi feito', 'Resultado'], [
    ['1. Coleta', 'Busca pelo tópico spring-boot na API do GitHub, em setembro de 2026, dividida por data de criação e, quando necessário, por faixas de estrelas.', '95.894 repositórios'],
    ['2. Filtragem', 'Critérios sobre os metadados: linguagem principal Java, não ser fork, não estar arquivado, envio de código a partir de 2022, não ser template, vazio ou lista de exercícios, criado até 2017.', '785 repositórios (22 + 763)'],
    ['3. Curadoria', 'Quatro regras, todas obrigatórias: finalidade não didática, não ser projeto de brinquedo, ter arquivo de build e ter testes automatizados.', '634 repositórios'],
    ['4. Extração CK', 'Clone com histórico completo, uma versão do código por era e sete medidas calculadas com a ferramenta CK.', '537 repositórios, 1.631 snapshots'],
    ['5. Detecção de IA', 'Busca de vestígios de agentes em arquivos, no .gitignore e nos commits de cada snapshot.', '88 com IA e 449 sem IA em E4'],
    ['6. Análise', 'Estatística descritiva por era, por grupo e para com e sem IA.', 'Tabelas 2 a 11 e Figuras 2 a 4'],
], [.17, .58, .25])
h('Por que o estudo é observacional, longitudinal e descritivo')
p('Observacional porque os repositórios são analisados como existem, sem intervenção. Longitudinal porque os mesmos repositórios são medidos em vários períodos. Descritivo porque os resultados são resumidos por estatística descritiva, sem testes de hipótese nem atribuição de causa.')
p('Não se exigiu número mínimo de estrelas. A justificativa de cada critério está na Tabela 1 do artigo, junto com quantos repositórios foram removidos e quantos restaram em cada passo.', 'small')

page('Critérios de inclusão e exclusão', 'Base: artigo, Tabela 1, p. 6, e slide 8. Na filtragem, cada repositório é contado no primeiro critério que não atende.')
table(['Critério', 'Etapa', 'Justificativa', 'Removidos', 'Restaram'], [
    ['Tópico spring-boot no GitHub', 'Coleta', 'Base de origem do estudo.', '-', '95.894'],
    ['CI1 Linguagem principal Java', 'Filtragem', 'A ferramenta CK mede apenas código Java.', '23.298', '72.596'],
    ['CE1 Fork ou espelho', 'Filtragem', 'Evita medir o mesmo código mais de uma vez.', '1.089', '71.507'],
    ['CE2 Arquivado ou desabilitado', 'Filtragem', 'Projeto sem manutenção.', '1.607', '69.900'],
    ['CI3 Envio de código a partir de 2022', 'Filtragem', 'Garante projeto ativo na era mais recente.', '16.615', '53.285'],
    ['CE3 Template, vazio ou lista de exercícios', 'Filtragem', 'Não contém um sistema a ser medido.', '866', '52.419'],
    ['CI2 Criado até 2017', 'Filtragem', 'Garante histórico em pelo menos três eras.', '51.634', '785'],
    ['Quatro regras ao mesmo tempo (CE4, CE5, CI4 e CI5)', 'Curadoria', 'Mantém projetos de engenharia de software.', '151', '634'],
    ['CI6 Medição válida em todas as eras', 'Extração CK', 'Compara os mesmos repositórios entre eras.', '97', '537'],
], [.30, .14, .28, .15, .13])
box('Por que a curadoria tem uma linha só',
    'As quatro regras da curadoria valem ao mesmo tempo, não em sequência: finalidade não didática (CE4), não ser projeto de brinquedo (CE5), arquivo de build (CI4) e testes automatizados (CI5). Isoladamente, 765, 768, 779 e 669 dos 785 repositórios atendem a cada regra; 634 atendem às quatro juntas. Os outros 151 falham em pelo menos uma, e 8 deles falham em mais de uma. Esses números isolados estão no texto da Seção 4 e no slide de apoio da curadoria.')
page('Eras, grupos e snapshots', 'Base: artigo, etapa Extração CK, pp. 6-7.')
table(['Era', 'Por que começa e termina ali'], [
    ['E1 (2009-2013)', 'Do ano de criação do repositório mais antigo até o último ano antes do Spring Boot 1.0 (abril de 2014).'],
    ['E2 (2014-2017)', 'Período da linha 1.x do Spring Boot, até o último ano antes da versão 2.0.'],
    ['E3 (2018-2021)', 'Do lançamento do Spring Boot 2.0 (março de 2018) até o último ano antes da disponibilidade geral de assistentes de IA.'],
    ['E4 (2022-2026)', 'Do ano em que o GitHub Copilot foi aberto a todos (junho de 2022) até outubro de 2026, quando o estado dos repositórios foi registrado.'],
], [.22, .78])
h('Por que dois grupos')
p('Um repositório só pode ser medido nas eras em que já existia. O grupo pioneiro (20, criado de 2009 a 2013) é medido em E1, E2, E3 e E4. O grupo principal (517, criado de 2014 a 2017) é medido em E2, E3 e E4. Assim, cada comparação entre eras usa sempre os mesmos repositórios.')
h('Qual versão do código representa cada era')
p('Em E1, E2 e E3, o snapshot é o último commit da branch principal com data dentro da era, seguindo a linha do primeiro pai. Em E4, por ser a era em curso, é o estado da branch principal registrado em outubro de 2026.')
box('Os 150 repositórios com E4 igual a E3',
    'Em 150 repositórios (2 pioneiros e 148 principais), a branch principal não recebeu commits a partir de 2022. O snapshot de E4 é igual ao de E3 e a variação entre as duas eras é zero. Todos os 150 estão no grupo sem IA.')
p('Dos 634 aprovados na curadoria, 97 saíram nesta etapa: 78 sem commit na branch principal em alguma era anterior a E4, 16 sem classes Java em alguma era e 3 por falha na extração.')

page('As sete medidas, em português simples', 'Base: artigo, Seção 2.2, p. 3, e slide 5. A Seção 4 cita apenas os nomes.')
table(['Medida', 'O que conta', 'Como ler'], [
    ['CBO', 'De quantos outros tipos a classe depende.', 'Maior valor, mais acoplamento.'],
    ['RFC', 'Quantos métodos diferentes a classe pode acionar.', 'Maior valor, mais comportamentos envolvidos.'],
    ['WMC', 'Soma dos pontos de decisão dos métodos da classe.', 'Maior valor, mais complexidade.'],
    ['DIT', 'Profundidade da classe na herança.', 'Começa em um.'],
    ['NOC', 'Subclasses diretas dentro do próprio projeto.', 'Zero quando o projeto não tem subclasses próprias.'],
    ['LCOM*', 'Falta de coesão, de zero a um.', 'Zero é coesão máxima.'],
    ['LOC/método', 'Linhas de código por método.', 'Medida complementar, fora da suíte CK original.'],
], [.16, .46, .38])
p('Cada repositório entra nas estatísticas com a média de suas classes, e todos os repositórios têm o mesmo peso. Classes com LCOM* indefinido ficam fora da média dessa métrica, e falhas de extração nunca viram zero.')
box('Por que aparece NOC igual a 0,000 nas tabelas',
    'Não é erro. O NOC conta subclasses dentro do próprio projeto, e muitos projetos pequenos não têm nenhuma. No grupo principal, mais da metade dos repositórios tem NOC zero em E2, por isso até a mediana é zero. As médias de todos os 1.631 snapshots foram recalculadas a partir dos arquivos brutos do CK e conferem.')
p('O tamanho do código é medido por arquivos Java e por linhas de código (LOC), sem contar linhas vazias ou só de comentário.')

page('Como ler as tabelas e os boxplots', 'Base: artigo, Seção 5.2, p. 8. Vale para as Tabelas 3 a 11 e as Figuras 2 a 4.')
table(['Elemento', 'O que mostra', 'Como ler'], [
    ['Tabela de estatísticas', 'Mínimo, média, mediana e máximo de cada métrica entre os repositórios, com as eras em colunas.', 'Compare a mesma estatística entre as eras.'],
    ['Tabela de comparação', 'Diferença entre as médias e entre as medianas de eras consecutivas e entre a primeira e a última era.', 'Valor positivo indica aumento.'],
    ['Boxplot', 'Distribuição de cada métrica por era.', 'A caixa vai do primeiro ao terceiro quartil, a linha é a mediana e o ponto é a média.'],
], [.24, .44, .32])
h('Média e mediana contam histórias diferentes')
p('A média é puxada por poucos repositórios muito grandes; a mediana mostra o repositório típico. No tamanho do código a distância é grande: em E4, o grupo pioneiro tem média de ' + inteiro(val('pioneiro','total_loc','E4')) + ' LOC e mediana de ' + inteiro(val('pioneiro','total_loc','E4','mediana')) + '.')
h('Por que a diferença entre médias vale como variação')
p('Os repositórios de cada grupo são os mesmos em todas as eras. Por isso, a diferença entre as médias de duas eras é igual à variação média dos repositórios.')
box('Máximo no lugar do desvio padrão',
    'As tabelas trocaram o desvio padrão pelo máximo a pedido do orientador. Os valores extremos além das hastes não são desenhados nos boxplots; o máximo está na tabela.')

page('O que mudou nas trajetórias', 'Base: artigo, Tabelas 3 a 6 e Figuras 2 e 3, pp. 8-11. Slides 12 e 13.')
rows = []
for chave, rotulo in metrics:
    rows.append([rotulo,
                 f"{fmt(val('pioneiro',chave,'E1'))} → {fmt(val('pioneiro',chave,'E4'))} ({dif('pioneiro',chave,'E1','E4')})",
                 f"{fmt(val('principal',chave,'E2'))} → {fmt(val('principal',chave,'E4'))} ({dif('principal',chave,'E2','E4')})"])
table(['Média', 'Pioneiro, E1 → E4', 'Principal, E2 → E4'], rows, [.20, .40, .40])
h('Comparações entre eras consecutivas (média do CBO)')
p(f"Pioneiro: {dif('pioneiro','avg_cbo','E1','E2')} de E1 para E2, {dif('pioneiro','avg_cbo','E2','E3')} de E2 para E3 e {dif('pioneiro','avg_cbo','E3','E4')} de E3 para E4. Principal: {dif('principal','avg_cbo','E2','E3')} de E2 para E3 e {dif('principal','avg_cbo','E3','E4')} de E3 para E4. O acoplamento cresceu em todas as comparações.")
h('O que dizer')
p('CBO e RFC cresceram nos dois grupos em todas as comparações entre eras. A média do WMC e a do LCOM* recuaram, e a herança (DIT e NOC) ficou estável. As variações foram maiores no grupo pioneiro, que é acompanhado por mais tempo e cujos projetos cresceram mais.')
box('Cuidado com o WMC do grupo principal',
    f"A média recuou ({dif('principal','avg_wmc','E2','E4')}), mas a mediana subiu ({dif('principal','avg_wmc','E2','E4','mediana')}). O artigo descreve a complexidade desse grupo como praticamente estável. No grupo pioneiro, quase toda a queda da média ocorreu entre E3 e E4 ({dif('pioneiro','avg_wmc','E3','E4')}).")

page('Tamanho do código', 'Base: artigo, Tabela 7, p. 11, e Tabela 11, p. 13. Slides 14 e 17.')
table(['Grupo', 'Mediana de LOC', 'Mediana de arquivos Java', 'Máximo de LOC em E4'], [
    ['Pioneiro (E1 → E4)', f"{inteiro(val('pioneiro','total_loc','E1','mediana'))} → {inteiro(val('pioneiro','total_loc','E4','mediana'))}", f"{inteiro(val('pioneiro','java_files','E1','mediana'))} → {inteiro(val('pioneiro','java_files','E4','mediana'))}", inteiro(val('pioneiro','total_loc','E4','max'))],
    ['Principal (E2 → E4)', f"{inteiro(val('principal','total_loc','E2','mediana'))} → {inteiro(val('principal','total_loc','E4','mediana'))}", f"{inteiro(val('principal','java_files','E2','mediana'))} → {inteiro(val('principal','java_files','E4','mediana'))}", inteiro(val('principal','total_loc','E4','max'))],
    ['Com IA (E2 → E4)', f"{inteiro(val('com_ia','total_loc','E2','mediana'))} → {inteiro(val('com_ia','total_loc','E4','mediana'))}", f"{inteiro(val('com_ia','java_files','E2','mediana'))} → {inteiro(val('com_ia','java_files','E4','mediana'))}", inteiro(val('com_ia','total_loc','E4','max'))],
    ['Sem IA (E2 → E4)', f"{inteiro(val('sem_ia','total_loc','E2','mediana'))} → {inteiro(val('sem_ia','total_loc','E4','mediana'))}", f"{inteiro(val('sem_ia','java_files','E2','mediana'))} → {inteiro(val('sem_ia','java_files','E4','mediana'))}", inteiro(val('sem_ia','total_loc','E4','max'))],
], [.25, .27, .25, .23])
p('Os dois grupos cresceram em todas as eras. O aumento de CBO e RFC ocorreu junto com o crescimento dos projetos, e métricas orientadas a objetos são sensíveis ao tamanho do sistema (El Emam et al., 2001).')
p(f"Em E4, os repositórios com IA têm em média {inteiro(val('com_ia','total_loc','E4'))} LOC, contra {inteiro(val('sem_ia','total_loc','E4'))} nos sem IA, cerca de treze vezes mais. Nas medianas a diferença é menor que três vezes ({inteiro(val('com_ia','total_loc','E4','mediana'))} contra {inteiro(val('sem_ia','total_loc','E4','mediana'))}), porque poucos repositórios muito grandes elevam a média.")
box('Se disserem que os máximos parecem estranhos',
    'São reais. Poucos repositórios têm mais de um milhão de linhas, e a maioria é pequena. Por isso o artigo apresenta a mediana junto com a média.')

page('IA: o resultado e a interpretação correta', 'Base: artigo, Seção 5.3, Tabelas 8 a 11 e Figura 4, pp. 11-13. Slides 15 a 17.')
table(['Média em E4', 'Com IA (88)', 'Sem IA (449)'],
      [[rotulo, fmt(val('com_ia', chave, 'E4')), fmt(val('sem_ia', chave, 'E4'))] for chave, rotulo in metrics], [.34, .33, .33])
h('A diferença se formou antes de E4')
p(f"Em E2, os dois grupos tinham CBO médio parecido ({fmt(val('com_ia','avg_cbo','E2'))} com IA e {fmt(val('sem_ia','avg_cbo','E2'))} sem IA). De E2 para E3, quando nenhum repositório tinha vestígio de IA, o grupo com IA variou {dif('com_ia','avg_cbo','E2','E3')} e o sem IA, {dif('sem_ia','avg_cbo','E2','E3')}. Em E3 o grupo com IA já era mais acoplado ({fmt(val('com_ia','avg_cbo','E3'))} contra {fmt(val('sem_ia','avg_cbo','E3'))}). De E3 para E4, as variações foram {dif('com_ia','avg_cbo','E3','E4')} e {dif('sem_ia','avg_cbo','E3','E4')}.")
h('Tipos de vestígio em E4 (Tabela 8)')
p(f"Marca de coautoria em commits: {EST['vestigios_ia_e4'].get('coauthor', 0)} repositórios. Arquivo ou diretório de configuração de agente: {EST['vestigios_ia_e4'].get('file', 0)}. Entrada no .gitignore: {EST['vestigios_ia_e4'].get('gitignore', 0)}. Conta de agente como autora de commits: {EST['vestigios_ia_e4'].get('author_identity', 0)}. Um repositório pode ter mais de um tipo, e nenhum vestígio foi encontrado em E1, E2 ou E3.")
box('E1 nas tabelas de IA',
    f"As eras E2, E3 e E4 foram medidas nos 537 repositórios. E1 só existe para os 20 criados até 2013 ({EST['n_medidos_em_e1']['Com IA']} com IA e {EST['n_medidos_em_e1']['Sem IA']} sem IA). As comparações com E1, marcadas com asterisco na Tabela 10, usam apenas esses repositórios. Com tão poucos, um único projeto muda a média; não tire conclusões dessas colunas.")
box('A frase segura',
    'Os projetos que registraram uso de IA são maiores, mais ativos e já eram mais acoplados antes. As diferenças descrevem o perfil desses projetos; o estudo não controla tamanho, domínio nem equipe e não permite dizer que a IA as causou.')

page('Os limites que tornam a defesa honesta', 'Base: artigo, Seção 6, p. 14, organizada segundo Wohlin et al. (2012). Slide 19.')
table(['Validade', 'Ameaça', 'O que foi feito'], [
    ['Construto', 'A ferramenta CK analisa o código sem resolver dependências externas compiladas. O detector de IA só encontra vestígios explícitos de um catálogo fixo de agentes.', 'Mesma versão do extrator em todas as eras; falhas nunca viram zero; "com IA" e "sem IA" referem-se só aos vestígios procurados.'],
    ['Interna', 'Tamanho do código, refatorações e mudanças de equipe variam junto com as métricas. Os 150 repositórios sem commits desde 2022 são todos do grupo sem IA.', 'Comparações sobre os mesmos repositórios; tamanho reportado junto às métricas; nenhuma causa atribuída à IA.'],
    ['Externa', 'A seleção depende do tópico spring-boot, da linguagem Java e de atividade a partir de 2022, o que favorece projetos que sobreviveram. O grupo pioneiro tem só 20 repositórios.', 'Grupos analisados separadamente; conclusões limitadas ao conjunto observado.'],
    ['Conclusão', 'Só há estatística descritiva, e as medições repetidas não são amostras independentes.', 'Sem testes de hipótese; peso igual por repositório; médias acompanhadas de mínimo, mediana e máximo.'],
], [.14, .45, .41])
p('O catálogo de agentes não cobre, por exemplo, correções automáticas de segurança nem bots de revisão citados como coautores. A ausência de vestígio não prova que a IA não foi usada.')
p('As regras de curadoria são heurísticas próprias e podem classificar repositórios de forma incorreta; elas foram definidas antes, aplicadas de forma determinística e as decisões ficam registradas.')

# ---------------------------------------------------------------------------
# Roteiro falado dos 21 slides de Divulgacao/Apresentacao/Apresentacao_TCC_II.pdf
# (slide, título, segundos previstos, fala). Os números vêm do mesmo JSON das tabelas.
# ---------------------------------------------------------------------------
v = lambda g, m, e, s='media': fmt(val(g, m, e, s))
loc = lambda g, e, s='mediana': inteiro(val(g, 'total_loc', e, s))
vest = EST['vestigios_ia_e4']
razao_loc = round(val('com_ia', 'total_loc', 'E4') / val('sem_ia', 'total_loc', 'E4'))

ROTEIRO = [
    (1, 'Capa', 15,
     'Boa noite a todos. Eu sou o Gabriel, este é o Guilherme, e vamos apresentar o nosso TCC, orientado pelo professor Cleiton Tavares: Evolução da Qualidade Estrutural de Projetos Spring Boot, uma análise longitudinal.'),
    (2, 'Quatro elementos situam o trabalho', 35,
     'Quatro elementos situam o trabalho. A qualidade interna trata das propriedades estruturais do código, como coesão e acoplamento, que podem ser medidas por análise estática. As métricas CK são os indicadores clássicos dessas propriedades em cada classe. O Spring Boot, lançado em 2014, tem mais de dez anos de histórico público no GitHub. E, desde 2022, assistentes de IA como o Copilot participam da codificação desses mesmos sistemas.'),
    (3, 'Problema e questão de pesquisa', 25,
     'Apesar disso, pouco se sabe sobre como a estrutura interna de projetos Spring Boot longevos se comportou ao longo do tempo. Os estudos que encontramos comparam projetos diferentes em um único momento. Daí a nossa questão de pesquisa: como a qualidade estrutural de projetos Spring Boot evoluiu ao longo dos anos?'),
    (4, 'Objetivos', 35,
     'O objetivo geral é avaliar a evolução da qualidade estrutural de projetos Spring Boot por meio de métricas CK, comparando projetos com e sem evidências de uso de IA. Para isso, temos três objetivos específicos: mensurar a qualidade dos códigos ao longo de diferentes eras; caracterizar a evolução desses repositórios em cada era; e comparar repositórios com e sem evidências de uso de IA.'),
    (5, 'Sete medidas descrevem a estrutura de cada classe', 30,
     'Medimos sete características de cada classe. CBO é o acoplamento, RFC é a resposta da classe e WMC é a complexidade. DIT e NOC descrevem a herança, LCOM é a falta de coesão, e linhas por método é uma medida complementar. Um cuidado de leitura: essas métricas são sensíveis ao tamanho do sistema, então uma variação descreve uma mudança, mas sozinha não prova melhora nem piora.'),
    (6, 'Dois estudos mais próximos deste trabalho', 35,
     'Dois estudos são os mais próximos do nosso. Aniche e colegas, em 2016, derivaram limiares de métricas em projetos Spring MVC e Android, mas comparando projetos em um único instante; nós acompanhamos os mesmos repositórios ao longo do tempo. Robbes e colegas, em 2026, mapearam vestígios de agentes de IA em mais de cento e vinte mil projetos, sem olhar para a estrutura do código; nós relacionamos esses vestígios às métricas.'),
    (7, 'Estudo observacional e longitudinal em seis etapas', 30,
     'O estudo é observacional, longitudinal e descritivo, e tem seis etapas. Coletamos os repositórios com o tópico spring-boot no GitHub; filtramos os criados entre 2009 e 2017 e com atividade recente; aplicamos uma curadoria; extraímos as métricas de uma versão do código por era; detectamos vestígios de IA; e analisamos tudo com estatística descritiva.'),
    (8, 'De 95.894 repositórios coletados a 537 analisados', 40,
     'Este é o funil da seleção. Partimos de 95.894 repositórios. A filtragem manteve os de linguagem principal Java, que não são fork nem estão arquivados, com envio de código a partir de 2022 e criados até 2017: restaram 785. A curadoria exigiu quatro regras ao mesmo tempo, que são finalidade não didática, não ser projeto de brinquedo, ter build e ter testes, e aprovou 634. Por fim, exigimos medição válida em todas as eras, chegando aos 537 analisados.'),
    (9, 'Quatro eras e dois grupos de repositórios', 40,
     'Dividimos o tempo em quatro eras, delimitadas por marcos: o Spring Boot 1.0 em 2014, a versão 2.0 em 2018 e a abertura do Copilot em 2022. Como um projeto só pode ser medido depois de criado, temos dois grupos: o pioneiro, com 20 repositórios medidos nas quatro eras, e o principal, com 517 medidos em três. Em cada era usamos o último commit da branch principal; em E4, o estado registrado em outubro de 2026.'),
    (10, 'Medição, detecção de IA e análise', 35,
     'De cada versão extraímos as sete métricas com a ferramenta CK, além do tamanho do código. A IA é identificada por vestígios no repositório: arquivos de configuração de agentes, entradas no gitignore, contas de agentes e marcas de coautoria nos commits. Quem tem ao menos um vestígio em E4 forma o grupo com IA. E a análise usa mínimo, média, mediana e máximo, com o mesmo peso para cada repositório.'),
    (11, '537 repositórios medidos em 1.631 snapshots', 40,
     'Passando aos resultados. Analisamos 537 repositórios em 1.631 versões do código. Em E4, 88 têm vestígios de IA e 449 não têm. Um detalhe que volta mais à frente: em 150 repositórios, a branch principal não recebeu commits desde 2022, então E4 é igual a E3 e a variação entre as duas eras é zero.'),
    (12, 'Pioneiro: acoplamento e resposta cresceram a cada era', 65,
     f"Começando pelo grupo pioneiro, os mesmos vinte projetos nas quatro eras. O acoplamento cresceu em todas as comparações: o CBO médio foi de {v('pioneiro','avg_cbo','E1')} em E1 para {v('pioneiro','avg_cbo','E4')} em E4, um aumento de {dif('pioneiro','avg_cbo','E1','E4')[1:]}. A resposta por classe seguiu o mesmo caminho: o RFC foi de {v('pioneiro','avg_rfc','E1')} para {v('pioneiro','avg_rfc','E4')}, com o maior salto entre E3 e E4. Já a complexidade não acompanhou: a média do WMC recuou de {v('pioneiro','avg_wmc','E1')} para {v('pioneiro','avg_wmc','E4')}, e quase toda essa queda ocorreu na última era. A falta de coesão também recuou, e a herança praticamente não mudou. Ou seja, as classes passaram a depender mais umas das outras, sem ficarem mais complexas nem menos coesas."),
    (13, 'Principal: mesma direção, com variações menores', 55,
     f"No grupo principal, com 517 projetos, a direção é a mesma, com variações menores. O CBO médio foi de {v('principal','avg_cbo','E2')} em E2 para {v('principal','avg_cbo','E4')} em E4, e o RFC, de {v('principal','avg_rfc','E2')} para {v('principal','avg_rfc','E4')}. Os dois cresceram nas duas comparações, mais entre E2 e E3 do que entre E3 e E4. A complexidade ficou praticamente estável: a média do WMC recuou um pouco, mas a mediana subiu, de {v('principal','avg_wmc','E2','mediana')} para {v('principal','avg_wmc','E4','mediana')}. Coesão e herança variaram pouco. Então o padrão do grupo pioneiro se repete em um conjunto muito maior de projetos."),
    (14, 'O código cresceu em todas as eras', 50,
     f"Essa evolução aconteceu junto com o crescimento do código. A mediana de linhas de código do grupo pioneiro foi de {loc('pioneiro','E1')} em E1 para {loc('pioneiro','E4')} em E4; no principal, de {loc('principal','E2')} para {loc('principal','E4')}. As médias são muito maiores que as medianas, porque poucos repositórios muito grandes, com mais de dois milhões de linhas, puxam a média; por isso mostramos as duas. A leitura conjunta é: à medida que os projetos cresceram, o acoplamento e a resposta aumentaram, sem aumento médio de complexidade nem de falta de coesão."),
    (15, 'Em E4, projetos com IA são mais acoplados e complexos', 60,
     f"Agora a comparação entre projetos com e sem IA, na era E4. Os 88 repositórios com vestígios têm médias maiores nas três métricas principais: CBO de {v('com_ia','avg_cbo','E4')} contra {v('sem_ia','avg_cbo','E4')}; RFC de {v('com_ia','avg_rfc','E4')} contra {v('sem_ia','avg_rfc','E4')}; e WMC de {v('com_ia','avg_wmc','E4')} contra {v('sem_ia','avg_wmc','E4')}. Coesão e herança ficaram próximas nos dois grupos. Os vestígios mais comuns foram a coautoria em commits, em {vest['coauthor']} repositórios, e os arquivos de configuração de agentes, em {vest['file']}. E nenhum vestígio foi encontrado nas eras anteriores. Mas essa diferença precisa ser lida com dois cuidados, que estão nos próximos slides."),
    (16, 'A diferença entre os grupos se formou antes de E4', 65,
     f"O primeiro cuidado: a diferença se formou antes de E4. Em E2, os dois grupos tinham praticamente o mesmo acoplamento: {v('com_ia','avg_cbo','E2')} e {v('sem_ia','avg_cbo','E2')}. De E2 para E3, quando nenhum repositório tinha vestígio de IA, o grupo que depois registraria IA subiu {dif('com_ia','avg_cbo','E2','E3')[1:]}, e o outro, {dif('sem_ia','avg_cbo','E2','E3')[1:]}. Então, em E3, ele já era mais acoplado: {v('com_ia','avg_cbo','E3')} contra {v('sem_ia','avg_cbo','E3')}. De E3 para E4 a distância aumentou mais um pouco, mas há um detalhe: os 150 repositórios que não receberam commits desde 2022 estão todos no grupo sem IA, e isso reduz a variação média desse grupo. Ou seja, o grupo com IA reúne projetos mais ativos, que já vinham em outra trajetória."),
    (17, 'Os projetos com IA também são maiores', 50,
     f"O segundo cuidado: os projetos com IA também são maiores. Em E4, a mediana é de {loc('com_ia','E4')} linhas de código, contra {loc('sem_ia','E4')} nos sem IA; na média, a diferença é de cerca de {razao_loc} vezes. E métricas orientadas a objetos são sensíveis ao tamanho do sistema. Como o estudo não controla tamanho, domínio nem equipe, as diferenças descrevem o perfil dos projetos que registraram o uso de IA, e não permitem afirmar que a IA as causou."),
    (18, 'Respostas aos objetivos', 50,
     'Resumindo pelos objetivos. No primeiro, medimos as sete métricas nos 537 repositórios em todas as eras de cada grupo. No segundo, o acoplamento e a resposta cresceram em todas as comparações, enquanto complexidade e falta de coesão não aumentaram na média, e isso acompanhou o crescimento do código. No terceiro, os projetos com IA têm médias maiores de CBO, RFC e WMC em E4, mas em bases maiores e que já eram mais acopladas em E3. Isso responde ao objetivo geral, sem atribuir a diferença à IA.'),
    (19, 'Ameaças à validade e como foram tratadas', 35,
     'Sobre as ameaças à validade. De construto: o CK não resolve dependências externas e o detector só vê vestígios explícitos; usamos a mesma versão do extrator em tudo e não lemos ausência de vestígio como ausência de uso. Interna: tamanho e equipe mudam junto com as métricas, por isso não atribuímos causa. Externa: a seleção favorece projetos longevos, e o grupo pioneiro é pequeno. E de conclusão: a estatística é apenas descritiva.'),
    (20, 'Conclusão e trabalhos futuros', 40,
     'Concluindo: nos mesmos repositórios, o acoplamento cresceu a cada era, enquanto a complexidade e a falta de coesão não aumentaram na média e a herança ficou estável. Os projetos com IA são mais acoplados em E4, mas são maiores e já eram mais acoplados antes, então não há atribuição causal. Como trabalhos futuros: controlar tamanho, domínio e equipe nessas comparações, investigar a IA no nível de método e de pull request, e ampliar o grupo pioneiro.'),
    (21, 'Obrigado', 10,
     'Obrigado. O pacote de replicação está no repositório indicado no slide. Ficamos à disposição para as perguntas.'),
]
BLOCOS = [('Introdução, fundamentação e trabalhos relacionados', 1, 6), ('Materiais e métodos', 7, 10),
          ('Resultados', 11, 18), ('Ameaças, conclusão e encerramento', 19, 21)]


def relogio(segundos):
    return f'{segundos // 60}:{segundos % 60:02d}'


def palavras_faladas(texto):
    """Estimativa de palavras ditas: um número com vírgula ou ponto vale quatro palavras; os demais, duas."""
    total = 0
    for termo in texto.split():
        nucleo = termo.strip('.,;:()')
        if any(c.isdigit() for c in nucleo):
            total += 4 if (',' in nucleo or '.' in nucleo) else 2
        else:
            total += 1
    return total


TOTAL_S = sum(r[2] for r in ROTEIRO)
TOTAL_PALAVRAS = sum(palavras_faladas(r[3]) for r in ROTEIRO)
assert 13 * 60 <= TOTAL_S <= 15 * 60, TOTAL_S

page(f'Roteiro cronometrado: {relogio(TOTAL_S)} minutos', 'Base: Divulgacao/Apresentacao/Apresentacao_TCC_II.pdf (21 slides). Alvo entre 13 e 15 minutos.')
acumulado = 0
linhas = []
for numero, titulo, segundos, _ in ROTEIRO:
    linhas.append([f'{numero:02d}', titulo, relogio(segundos), f'{relogio(acumulado)} - {relogio(acumulado + segundos)}'])
    acumulado += segundos
table(['Slide', 'Título', 'Duração', 'Relógio'], linhas, [.10, .56, .14, .20])
p(' | '.join(f"<b>{nome}:</b> {relogio(sum(r[2] for r in ROTEIRO if a <= r[0] <= b))}" for nome, a, b in BLOCOS) + '.', 'small')
p(f'Os resultados (slides 11 a 18) ficam com mais da metade do tempo, como pediu o orientador. As falas somam cerca de {TOTAL_PALAVRAS} palavras, contando os números por extenso: de {relogio(round(TOTAL_PALAVRAS / 150 * 60))} em ritmo rápido (150 palavras por minuto) a {relogio(round(TOTAL_PALAVRAS / 130 * 60))} em ritmo calmo (130) de fala contínua. O restante do tempo previsto é a folga para trocar de slide e apontar as tabelas; falando com calma, a apresentação fica entre 13 e 14 minutos.', 'small')

page('Como usar o roteiro', 'As falas das próximas páginas são para estudar e adaptar, não para ler na hora.')
table(['Ponto de controle', 'Relógio esperado', 'Se estiver atrasado'], [
    ['Fim do slide 6 (trabalhos relacionados)', relogio(sum(r[2] for r in ROTEIRO if r[0] <= 6)), 'Nos slides 7 e 10, diga só a frase de abertura.'],
    ['Fim do slide 10 (método)', relogio(sum(r[2] for r in ROTEIRO if r[0] <= 10)), 'No slide 11, diga só os quatro números.'],
    ['Fim do slide 14 (evolução e tamanho)', relogio(sum(r[2] for r in ROTEIRO if r[0] <= 14)), 'No slide 15, não cite os tipos de vestígio.'],
    ['Fim do slide 18 (sumarização)', relogio(sum(r[2] for r in ROTEIRO if r[0] <= 18)), 'No slide 19, uma frase por tipo de validade; no 20, só as conclusões.'],
], [.40, .20, .40])
h('Divisão sugerida entre os dois')
p('Uma única troca, no início dos resultados: um apresenta os slides 1 a 10 (introdução e método, ' + relogio(sum(r[2] for r in ROTEIRO if r[0] <= 10)) + ') e o outro, os slides 11 a 21 (resultados e fechamento, ' + relogio(sum(r[2] for r in ROTEIRO if r[0] > 10)) + '). É só uma sugestão; ajustem a saudação do slide 1 e esta divisão ao que combinarem.')
h('Como dizer os números')
p('Diga cada número uma vez e aponte para ele no slide. Nos slides 12, 13, 15 e 16, não leia a tabela inteira: o roteiro cita apenas as células que sustentam a frase do título. Se preferirem, arredondem na fala (por exemplo, "de 4,77 para 5,67"), porque o valor exato está no slide.')
h('Onde não cortar')
p('Os slides 16 e 17 são os que protegem a apresentação da pergunta "a IA piorou o código?". Mesmo com atraso, digam as duas ideias: a diferença já existia em E3, e os projetos com IA são maiores.')
box('Slides de apoio',
    'Depois do slide 21 há quatro slides que não entram no tempo: as quatro regras da curadoria com as contagens isoladas (765, 768, 779 e 669) e os boxplots do grupo pioneiro, do grupo principal e de com e sem IA. Usem só se a banca perguntar.')

PAGINAS = [('Introdução, fundamentação e trabalhos relacionados', 1, 6), ('Materiais e métodos', 7, 10),
           ('Resultados: caracterização e evolução por grupo', 11, 14), ('Resultados: com e sem IA e sumarização', 15, 18),
           ('Ameaças, conclusão e encerramento', 19, 21)]
for nome, a, b in PAGINAS:
    page(f'Roteiro falado: slides {a} a {b}', f"{nome}. Duração prevista: {relogio(sum(r[2] for r in ROTEIRO if a <= r[0] <= b))}.")
    for numero, titulo, segundos, fala in ROTEIRO:
        if a <= numero <= b:
            story.append(KeepTogether([Paragraph(f'Slide {numero:02d} · {titulo} · {relogio(segundos)}', STYLES['sub']),
                                       Paragraph(fala, STYLES['body'])]))

MD = ROOT / 'docs/defesa/roteiro_apresentacao_20261204.md'
md = ['# Roteiro da apresentação do TCC II', '',
      f'Slides: `Divulgacao/Apresentacao/Apresentacao_TCC_II.pdf` (21 slides). Duração prevista: {relogio(TOTAL_S)} (alvo entre 13 e 15 minutos).',
      'Gerado por `docs/defesa/gerar_guia_20261204.py`; os números vêm de `pipeline_oficial_tcc/06_tabelas_artigo/estatisticas_descritivas.json`.', '',
      '| Slide | Título | Duração | Relógio |', '|---|---|---|---|']
acumulado = 0
for numero, titulo, segundos, _ in ROTEIRO:
    md.append(f'| {numero:02d} | {titulo} | {relogio(segundos)} | {relogio(acumulado)} - {relogio(acumulado + segundos)} |')
    acumulado += segundos
for nome, a, b in BLOCOS:
    md += ['', f"## {nome} ({relogio(sum(r[2] for r in ROTEIRO if a <= r[0] <= b))})"]
    for numero, titulo, segundos, fala in ROTEIRO:
        if a <= numero <= b:
            md += ['', f'### Slide {numero:02d} · {titulo} ({relogio(segundos)})', '', fala]
MD.write_text('\n'.join(md) + '\n', encoding='utf-8')

page('Perguntas prováveis: seleção e método', 'Treino: responda primeiro em 20 a 40 segundos. Aprofunde somente se a banca pedir.')
qa('Por que não filtraram por estrelas?', 'Para não restringir o estudo a projetos populares. Munaiah et al. (2017) mostram que selecionar por estrelas tem precisão de 97%, mas revocação de 32%. Usamos evidências de prática de engenharia: build, testes e finalidade não didática.')
qa('Por que a Tabela 1 não mostra as quatro regras da curadoria separadas?', 'Porque elas não são passos em sequência: valem ao mesmo tempo. A tabela mostra quantos restaram depois da curadoria (634), como faz com a extração CK. A contagem de cada regra isolada está no texto e no slide de apoio.')
qa('Vocês usaram o RepoReaper?', 'Não executamos a ferramenta. Usamos a ideia de selecionar projetos de engenharia, com quatro regras próprias e mais simples.')
qa('Por que criados até 2017?', 'Para que cada repositório tenha histórico em pelo menos três eras.')
qa('Por que exigir medição em todas as eras?', 'Para comparar sempre os mesmos repositórios. O custo é um viés a favor de projetos que sobreviveram, declarado nas ameaças.')
qa('E4 usa um commit de 2022 em diante?', 'Não necessariamente. E4 é o estado da branch principal registrado em outubro de 2026. Em 150 repositórios esse estado é igual ao de E3.')
qa('Como sabem que um projeto usou IA?', 'Não sabemos se usou; sabemos se deixou vestígio: arquivo de configuração de agente, entrada no .gitignore, conta de agente como autora ou marca de coautoria em commits, como em Robbes et al. (2026).')
qa('Por que projetos anteriores a 2014 aparecem como Spring Boot?', 'A seleção usa o tópico spring-boot atual do repositório. Os 20 pioneiros foram criados antes do Spring Boot 1.0 e são medidos desde E1, que serve como ponto de partida desses projetos.')

page('Perguntas prováveis: métricas e resultados', 'Use os números da versão final e a linguagem observacional.')
qa('O que significa "caracterizar a evolução" no objetivo (ii)?', 'Descrever como as medidas variaram de uma era para a outra nos mesmos repositórios (Tabelas 4 e 6) e como o tamanho do código mudou junto (Tabela 7).')
qa('O acoplamento aumentou muito?', f"Aumentou em todas as comparações, mas em valores moderados: {dif('pioneiro','avg_cbo','E1','E4')} no grupo pioneiro em quatro eras e {dif('principal','avg_cbo','E2','E4')} no principal em três.")
qa('Isso significa que a qualidade piorou?', 'Não afirmamos isso. O acoplamento cresceu junto com o tamanho dos projetos, enquanto a complexidade e a falta de coesão não aumentaram na média. As métricas pedem leitura conjunta.')
qa('Por que média e mediana?', 'Porque poucos repositórios muito grandes puxam a média. A mediana mostra o repositório típico, e o boxplot mostra a distribuição.')
qa('Por que há zeros nas tabelas?', 'NOC zero indica projeto sem subclasses próprias; RFC e LCOM* mínimos iguais a zero vêm de projetos com uma ou duas classes. Os valores foram conferidos com os arquivos brutos.')
qa('A IA piorou o código?', 'O estudo não permite dizer isso. Os projetos com IA são maiores, mais ativos e já eram mais acoplados em E3, quando nenhum tinha vestígio de IA.')
qa('Por que não fizeram teste estatístico?', 'O estudo é descritivo. As medições repetidas dos mesmos repositórios não são amostras independentes, e os grupos de IA diferem em tamanho e atividade. Controles multivariados ficam como trabalho futuro.')
qa('Qual a diferença para Robbes et al.?', 'Eles medem quantos projetos adotaram agentes. Nós usamos os mesmos tipos de vestígio para comparar as métricas CK de quem os tem e de quem não os tem.')

page('Frases para evitar e plano de estudo', 'O objetivo é defender o alcance real do trabalho.')
table(['Evite dizer', 'Diga'], [
    ['A IA aumentou o acoplamento.', 'Os projetos com vestígios de IA têm acoplamento médio maior, em bases de código maiores e que já eram mais acopladas.'],
    ['Projetos sem IA.', 'Projetos sem vestígios detectados de IA; no artigo, grupo sem IA.'],
    ['Usamos o RepoReaper.', 'Usamos regras próprias, inspiradas em Munaiah et al. (2017).'],
    ['A qualidade piorou.', 'O acoplamento e a resposta por classe cresceram; complexidade e coesão não pioraram na média.'],
    ['Amostra final.', 'Repositórios analisados.'],
    ['Porte físico.', 'Tamanho do código.'],
    ['1.631 projetos.', '537 repositórios medidos em 1.631 snapshots.'],
], [.38, .62])
h('Plano de estudo')
p('Primeiro, entendam as páginas de método deste guia (objetivos, etapas, critérios, eras e medidas). Depois, expliquem em voz alta as páginas de resultados olhando para os slides 11 a 18. Ensaiem o roteiro com cronômetro, primeiro lendo e depois só com os slides, e treinem as perguntas sem ler as respostas.')
h('Onde encontrar cada coisa no artigo')
p('Introdução, pp. 2-3. Fundamentação, p. 3. Trabalhos relacionados, pp. 3-4. Método, pp. 5-8. Caracterização dos repositórios, p. 8. Evolução por grupo, pp. 8-11. Com e sem IA, pp. 11-13. Sumarização, p. 14. Ameaças, p. 14. Conclusão, p. 15. Os números deste guia são lidos de pipeline_oficial_tcc/06_tabelas_artigo/estatisticas_descritivas.json, o mesmo arquivo que gera as tabelas do artigo.')
box('Encerramento sugerido',
    'Nossa contribuição é mostrar como a estrutura dos mesmos projetos Spring Boot mudou ao longo de quatro eras. Os resultados descrevem trajetórias e diferenças de perfil; atribuir efeitos à IA exige controles que ficam como trabalho futuro.')


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(LINE)
    canvas.line(48, 40, A4[0]-48, 40)
    canvas.setFillColor(MUTED)
    canvas.setFont('Study', 8)
    canvas.drawString(48, 27, 'TCC Spring Boot | Guia de estudo | Versão de 04/12/2026')
    canvas.drawRightString(A4[0]-48, 27, f'{doc.page:02d} / {len(page_titles):02d}')
    canvas.restoreState()


OUT.parent.mkdir(parents=True, exist_ok=True)
doc = SimpleDocTemplate(str(OUT), pagesize=A4, rightMargin=48, leftMargin=48, topMargin=40, bottomMargin=54,
                        title='Guia de estudo e defesa - TCC Spring', author='Material de apoio para Gabriel Ferreira e Guilherme Augusto',
                        subject='Preparação de defesa de 13 a 15 minutos; artigo de 537 repositórios')
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(json.dumps({'pdf': str(OUT), 'intended_pages': len(page_titles), 'page_titles': page_titles,
                  'sha256': hashlib.sha256(OUT.read_bytes()).hexdigest()}, ensure_ascii=False, indent=2))
