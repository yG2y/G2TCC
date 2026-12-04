# Roteiro da apresentação do TCC II

Slides: `Divulgacao/Apresentacao/Apresentacao_TCC_II.pdf` (21 slides). Duração prevista: 14:00 (alvo entre 13 e 15 minutos).
Gerado por `docs/defesa/gerar_guia_20261204.py`; os números vêm de `pipeline_oficial_tcc/06_tabelas_artigo/estatisticas_descritivas.json`.

| Slide | Título | Duração | Relógio |
|---|---|---|---|
| 01 | Capa | 0:15 | 0:00 - 0:15 |
| 02 | Quatro elementos situam o trabalho | 0:35 | 0:15 - 0:50 |
| 03 | Problema e questão de pesquisa | 0:25 | 0:50 - 1:15 |
| 04 | Objetivos | 0:35 | 1:15 - 1:50 |
| 05 | Sete medidas descrevem a estrutura de cada classe | 0:30 | 1:50 - 2:20 |
| 06 | Dois estudos mais próximos deste trabalho | 0:35 | 2:20 - 2:55 |
| 07 | Estudo observacional e longitudinal em seis etapas | 0:30 | 2:55 - 3:25 |
| 08 | De 95.894 repositórios coletados a 537 analisados | 0:40 | 3:25 - 4:05 |
| 09 | Quatro eras e dois grupos de repositórios | 0:40 | 4:05 - 4:45 |
| 10 | Medição, detecção de IA e análise | 0:35 | 4:45 - 5:20 |
| 11 | 537 repositórios medidos em 1.631 snapshots | 0:40 | 5:20 - 6:00 |
| 12 | Pioneiro: acoplamento e resposta cresceram a cada era | 1:05 | 6:00 - 7:05 |
| 13 | Principal: mesma direção, com variações menores | 0:55 | 7:05 - 8:00 |
| 14 | O código cresceu em todas as eras | 0:50 | 8:00 - 8:50 |
| 15 | Em E4, projetos com IA são mais acoplados e complexos | 1:00 | 8:50 - 9:50 |
| 16 | A diferença entre os grupos se formou antes de E4 | 1:05 | 9:50 - 10:55 |
| 17 | Os projetos com IA também são maiores | 0:50 | 10:55 - 11:45 |
| 18 | Respostas aos objetivos | 0:50 | 11:45 - 12:35 |
| 19 | Ameaças à validade e como foram tratadas | 0:35 | 12:35 - 13:10 |
| 20 | Conclusão e trabalhos futuros | 0:40 | 13:10 - 13:50 |
| 21 | Obrigado | 0:10 | 13:50 - 14:00 |

## Introdução, fundamentação e trabalhos relacionados (2:55)

### Slide 01 · Capa (0:15)

Boa noite a todos. Eu sou o Gabriel, este é o Guilherme, e vamos apresentar o nosso TCC, orientado pelo professor Cleiton Tavares: Evolução da Qualidade Estrutural de Projetos Spring Boot, uma análise longitudinal.

### Slide 02 · Quatro elementos situam o trabalho (0:35)

Quatro elementos situam o trabalho. A qualidade interna trata das propriedades estruturais do código, como coesão e acoplamento, que podem ser medidas por análise estática. As métricas CK são os indicadores clássicos dessas propriedades em cada classe. O Spring Boot, lançado em 2014, tem mais de dez anos de histórico público no GitHub. E, desde 2022, assistentes de IA como o Copilot participam da codificação desses mesmos sistemas.

### Slide 03 · Problema e questão de pesquisa (0:25)

Apesar disso, pouco se sabe sobre como a estrutura interna de projetos Spring Boot longevos se comportou ao longo do tempo. Os estudos que encontramos comparam projetos diferentes em um único momento. Daí a nossa questão de pesquisa: como a qualidade estrutural de projetos Spring Boot evoluiu ao longo dos anos?

### Slide 04 · Objetivos (0:35)

O objetivo geral é avaliar a evolução da qualidade estrutural de projetos Spring Boot por meio de métricas CK, comparando projetos com e sem evidências de uso de IA. Para isso, temos três objetivos específicos: mensurar a qualidade dos códigos ao longo de diferentes eras; caracterizar a evolução desses repositórios em cada era; e comparar repositórios com e sem evidências de uso de IA.

### Slide 05 · Sete medidas descrevem a estrutura de cada classe (0:30)

Medimos sete características de cada classe. CBO é o acoplamento, RFC é a resposta da classe e WMC é a complexidade. DIT e NOC descrevem a herança, LCOM é a falta de coesão, e linhas por método é uma medida complementar. Um cuidado de leitura: essas métricas são sensíveis ao tamanho do sistema, então uma variação descreve uma mudança, mas sozinha não prova melhora nem piora.

### Slide 06 · Dois estudos mais próximos deste trabalho (0:35)

Dois estudos são os mais próximos do nosso. Aniche e colegas, em 2016, derivaram limiares de métricas em projetos Spring MVC e Android, mas comparando projetos em um único instante; nós acompanhamos os mesmos repositórios ao longo do tempo. Robbes e colegas, em 2026, mapearam vestígios de agentes de IA em mais de cento e vinte mil projetos, sem olhar para a estrutura do código; nós relacionamos esses vestígios às métricas.

## Materiais e métodos (2:25)

### Slide 07 · Estudo observacional e longitudinal em seis etapas (0:30)

O estudo é observacional, longitudinal e descritivo, e tem seis etapas. Coletamos os repositórios com o tópico spring-boot no GitHub; filtramos os criados entre 2009 e 2017 e com atividade recente; aplicamos uma curadoria; extraímos as métricas de uma versão do código por era; detectamos vestígios de IA; e analisamos tudo com estatística descritiva.

### Slide 08 · De 95.894 repositórios coletados a 537 analisados (0:40)

Este é o funil da seleção. Partimos de 95.894 repositórios. A filtragem manteve os de linguagem principal Java, que não são fork nem estão arquivados, com envio de código a partir de 2022 e criados até 2017: restaram 785. A curadoria exigiu quatro regras ao mesmo tempo, que são finalidade não didática, não ser projeto de brinquedo, ter build e ter testes, e aprovou 634. Por fim, exigimos medição válida em todas as eras, chegando aos 537 analisados.

### Slide 09 · Quatro eras e dois grupos de repositórios (0:40)

Dividimos o tempo em quatro eras, delimitadas por marcos: o Spring Boot 1.0 em 2014, a versão 2.0 em 2018 e a abertura do Copilot em 2022. Como um projeto só pode ser medido depois de criado, temos dois grupos: o pioneiro, com 20 repositórios medidos nas quatro eras, e o principal, com 517 medidos em três. Em cada era usamos o último commit da branch principal; em E4, o estado registrado em outubro de 2026.

### Slide 10 · Medição, detecção de IA e análise (0:35)

De cada versão extraímos as sete métricas com a ferramenta CK, além do tamanho do código. A IA é identificada por vestígios no repositório: arquivos de configuração de agentes, entradas no gitignore, contas de agentes e marcas de coautoria nos commits. Quem tem ao menos um vestígio em E4 forma o grupo com IA. E a análise usa mínimo, média, mediana e máximo, com o mesmo peso para cada repositório.

## Resultados (7:15)

### Slide 11 · 537 repositórios medidos em 1.631 snapshots (0:40)

Passando aos resultados. Analisamos 537 repositórios em 1.631 versões do código. Em E4, 88 têm vestígios de IA e 449 não têm. Um detalhe que volta mais à frente: em 150 repositórios, a branch principal não recebeu commits desde 2022, então E4 é igual a E3 e a variação entre as duas eras é zero.

### Slide 12 · Pioneiro: acoplamento e resposta cresceram a cada era (1:05)

Começando pelo grupo pioneiro, os mesmos vinte projetos nas quatro eras. O acoplamento cresceu em todas as comparações: o CBO médio foi de 4,769 em E1 para 5,666 em E4, um aumento de 0,897. A resposta por classe seguiu o mesmo caminho: o RFC foi de 7,624 para 9,994, com o maior salto entre E3 e E4. Já a complexidade não acompanhou: a média do WMC recuou de 7,845 para 7,076, e quase toda essa queda ocorreu na última era. A falta de coesão também recuou, e a herança praticamente não mudou. Ou seja, as classes passaram a depender mais umas das outras, sem ficarem mais complexas nem menos coesas.

### Slide 13 · Principal: mesma direção, com variações menores (0:55)

No grupo principal, com 517 projetos, a direção é a mesma, com variações menores. O CBO médio foi de 5,434 em E2 para 5,688 em E4, e o RFC, de 6,736 para 7,636. Os dois cresceram nas duas comparações, mais entre E2 e E3 do que entre E3 e E4. A complexidade ficou praticamente estável: a média do WMC recuou um pouco, mas a mediana subiu, de 4,786 para 4,910. Coesão e herança variaram pouco. Então o padrão do grupo pioneiro se repete em um conjunto muito maior de projetos.

### Slide 14 · O código cresceu em todas as eras (0:50)

Essa evolução aconteceu junto com o crescimento do código. A mediana de linhas de código do grupo pioneiro foi de 6.888 em E1 para 33.071 em E4; no principal, de 1.308 para 2.213. As médias são muito maiores que as medianas, porque poucos repositórios muito grandes, com mais de dois milhões de linhas, puxam a média; por isso mostramos as duas. A leitura conjunta é: à medida que os projetos cresceram, o acoplamento e a resposta aumentaram, sem aumento médio de complexidade nem de falta de coesão.

### Slide 15 · Em E4, projetos com IA são mais acoplados e complexos (1:00)

Agora a comparação entre projetos com e sem IA, na era E4. Os 88 repositórios com vestígios têm médias maiores nas três métricas principais: CBO de 6,116 contra 5,603; RFC de 9,632 contra 7,350; e WMC de 6,975 contra 5,600. Coesão e herança ficaram próximas nos dois grupos. Os vestígios mais comuns foram a coautoria em commits, em 42 repositórios, e os arquivos de configuração de agentes, em 40. E nenhum vestígio foi encontrado nas eras anteriores. Mas essa diferença precisa ser lida com dois cuidados, que estão nos próximos slides.

### Slide 16 · A diferença entre os grupos se formou antes de E4 (1:05)

O primeiro cuidado: a diferença se formou antes de E4. Em E2, os dois grupos tinham praticamente o mesmo acoplamento: 5,374 e 5,437. De E2 para E3, quando nenhum repositório tinha vestígio de IA, o grupo que depois registraria IA subiu 0,524, e o outro, 0,123. Então, em E3, ele já era mais acoplado: 5,899 contra 5,560. De E3 para E4 a distância aumentou mais um pouco, mas há um detalhe: os 150 repositórios que não receberam commits desde 2022 estão todos no grupo sem IA, e isso reduz a variação média desse grupo. Ou seja, o grupo com IA reúne projetos mais ativos, que já vinham em outra trajetória.

### Slide 17 · Os projetos com IA também são maiores (0:50)

O segundo cuidado: os projetos com IA também são maiores. Em E4, a mediana é de 5.517 linhas de código, contra 2.025 nos sem IA; na média, a diferença é de cerca de 13 vezes. E métricas orientadas a objetos são sensíveis ao tamanho do sistema. Como o estudo não controla tamanho, domínio nem equipe, as diferenças descrevem o perfil dos projetos que registraram o uso de IA, e não permitem afirmar que a IA as causou.

### Slide 18 · Respostas aos objetivos (0:50)

Resumindo pelos objetivos. No primeiro, medimos as sete métricas nos 537 repositórios em todas as eras de cada grupo. No segundo, o acoplamento e a resposta cresceram em todas as comparações, enquanto complexidade e falta de coesão não aumentaram na média, e isso acompanhou o crescimento do código. No terceiro, os projetos com IA têm médias maiores de CBO, RFC e WMC em E4, mas em bases maiores e que já eram mais acopladas em E3. Isso responde ao objetivo geral, sem atribuir a diferença à IA.

## Ameaças, conclusão e encerramento (1:25)

### Slide 19 · Ameaças à validade e como foram tratadas (0:35)

Sobre as ameaças à validade. De construto: o CK não resolve dependências externas e o detector só vê vestígios explícitos; usamos a mesma versão do extrator em tudo e não lemos ausência de vestígio como ausência de uso. Interna: tamanho e equipe mudam junto com as métricas, por isso não atribuímos causa. Externa: a seleção favorece projetos longevos, e o grupo pioneiro é pequeno. E de conclusão: a estatística é apenas descritiva.

### Slide 20 · Conclusão e trabalhos futuros (0:40)

Concluindo: nos mesmos repositórios, o acoplamento cresceu a cada era, enquanto a complexidade e a falta de coesão não aumentaram na média e a herança ficou estável. Os projetos com IA são mais acoplados em E4, mas são maiores e já eram mais acoplados antes, então não há atribuição causal. Como trabalhos futuros: controlar tamanho, domínio e equipe nessas comparações, investigar a IA no nível de método e de pull request, e ampliar o grupo pioneiro.

### Slide 21 · Obrigado (0:10)

Obrigado. O pacote de replicação está no repositório indicado no slide. Ficamos à disposição para as perguntas.
