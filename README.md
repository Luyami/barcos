# Maré de Resgate

Jogo de estratégia para um jogador, desenvolvido em **Python e Pygame** para a disciplina de Inteligência Computacional Aplicada a Jogos. Você comanda uma lancha de resgate em três arquipélagos. Cada equipe tem um prazo. Você escolhe em que ordem atendê-las, enquanto um piloto adversário prepara a própria rota usando um algoritmo genético. O A* guia os dois barcos pelos canais entre as ilhas.

![Carta do Canal das Garças durante o planejamento. A linha laranja liga o porto e as três chamadas já escolhidas. O painel mostra os horários previstos e o progresso do piloto genético.](carta.png)

## Instalação e execução

Extraia o ZIP e abra um terminal na pasta `MareDeResgate`, onde está `jogar.py`. A versão usada na validação foi **Python 3.12.14 com Pygame 2.6.1 no Windows**. Com Python 3.12 instalado, execute no PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe jogar.py
```

No Linux ou macOS, os comandos equivalentes são:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python jogar.py
```

A instalação baixa o Pygame. Depois disso, o jogo funciona offline. O próprio Pygame desenha a carta, os barcos e os painéis.

## Como jogar

1. **Planeje.** Clique nas equipes no mapa ou na lista. Cada seleção acrescenta uma parada. Clicar novamente remove a equipe e recalcula os horários. O porto é indicado por **P**. O número ao lado da sequência inclui a volta ao porto.
2. **Leia os prazos.** Em uma indicação como **11 / 13 min**, o barco chega no minuto 11 e o prazo termina no minuto 13. Chegar no minuto exato vale o resgate. Cruzar uma chamada a caminho de outra equipe só conta como passagem. O resgate acontece na parada programada.
3. **Navegue.** Depois de selecionar as cinco equipes, inicie a missão. Sua lancha segue a linha laranja contínua e o piloto segue a linha verde pontilhada. Os barcos partem juntos e cada um atende sua própria cópia das chamadas. O placar registra as equipes salvas à medida que os barcos chegam.
4. **Compare.** Vence quem salva mais equipes. Com o mesmo número de resgates, vence quem retorna ao porto em menos minutos. Igualar os dois números também libera a próxima carta. Uma derrota permite replanejar a operação. A terceira vitória conclui a campanha.

| Controle | Ação |
| --- | --- |
| Clique em uma equipe ou use 1 a 5 | Adiciona ou remove a chamada durante o planejamento |
| Backspace ou **Desfazer** | Retira a última chamada selecionada |
| G | Mostra ou oculta a rota atual do piloto durante o planejamento |
| A | Mostra ou oculta os traçados na carta |
| Enter ou Espaço | Inicia a missão, pausa ou retoma a viagem e aciona o botão principal do resultado |
| V ou botão **Velocidade** | Alterna entre 1×, 2× e 4× durante a viagem |
| Esc | Fecha o jogo |

## Os dois conceitos de inteligência computacional

### Pathfinding com A*

O A* resolve a pergunta **“Como chegar à próxima equipe?”**. Cada carta é uma grade de 19 × 13 células. A água permite movimentos para cima, para baixo, para a esquerda e para a direita. Cada passo custa um minuto simulado. As ilhas são obstáculos.

A fila de prioridade ordena as células por `f(n) = g(n) + h(n)`. A parcela `g` representa o custo percorrido desde a origem. A parcela `h` é a distância Manhattan até o destino, calculada por `|Δx| + |Δy|`. Como só há movimentos ortogonais de custo unitário, essa distância é um limite inferior para o custo real. Ao alcançar o destino, o algoritmo reconstrói um caminho mínimo pelos predecessores registrados.

No **Canal das Garças**, ir de **B10** (porto) a **C2** (equipe 1) daria nove passos em água livre. A ilha no trajeto obriga a lancha a percorrer **11 passos**. Para reproduzir o exemplo, selecione apenas a equipe 1 e observe a linha laranja e a chegada prevista.

A carta permanece fixa durante uma operação. Assim, o jogo calcula os **15 pares** entre os seis pontos de interesse uma única vez por carregamento de carta. O trajeto inverso tem o mesmo custo e é armazenado junto com o de ida. Tanto a animação quanto a avaliação genética consultam esses caminhos.

### Algoritmo genético

O piloto resolve a pergunta **“Em que ordem atender as equipes?”**. Cada indivíduo é uma permutação das cinco chamadas. O cromossomo `(1, 3, 2, 4, 5)` significa sair do porto, visitar as equipes nessa ordem e voltar. O porto fica implícito nas duas extremidades.

| Etapa | Implementação |
| --- | --- |
| Inicialização | 18 permutações aleatórias. Uma semente por operação permite repetir a mesma disputa. |
| Aptidão (*fitness*) | Par ordenado `(equipes salvas no prazo, −minutos totais)`. A comparação prioriza os resgates e usa o tempo para desempatar. |
| Seleção | Para escolher cada pai, sorteiam-se três indivíduos e seleciona-se o de maior aptidão. |
| Cruzamento ordenado (OX) | O filho recebe um segmento do primeiro pai. As posições livres são preenchidas em ordem circular com as chamadas restantes do segundo pai. Cada equipe aparece uma única vez. |
| Mutação | Cada filho tem 22% de chance de trocar duas chamadas de posição. |
| Elitismo e parada | As duas melhores rotas passam intactas para a geração seguinte. Após 35 gerações, o piloto navega com a melhor rota encontrada. |

A avaliação soma os custos dos trechos do A* até cada parada, compara a chegada com o prazo e inclui o retorno no tempo final. Uma rota com cinco resgates em 66 minutos supera uma com quatro em 60. Entre duas que salvam cinco equipes, 62 minutos superam 66.

Durante o planejamento, o painel **Piloto genético** mostra a melhor solução da geração. O gráfico registra a quantidade de equipes salvas. Melhorias apenas no tempo aparecem no valor em minutos, mesmo quando a linha do gráfico fica horizontal. Pressione **G** para acompanhar o trajeto correspondente. Se a partida começar cedo, o jogo conclui as gerações restantes antes da largada, mantendo o mesmo adversário para todas as tentativas.

## Práticas de Engenharia de Software

| Prática | Aplicação e efeito |
| --- | --- |
| Separação de responsabilidades | `mare/navigation.py` cuida da busca, `mare/evolution.py` dos operadores genéticos, `mare/rescue.py` da avaliação das viagens e `mare/game.py` da partida. Essas regras podem ser executadas e testadas sem uma janela. |
| Reutilização das regras | `Waters` fornece a ambos os barcos os mesmos caminhos, prazos e cálculo de aptidão. Isso mantém a previsão do painel, o placar e a simulação coerentes. |
| Injeção de dependência | `Pilot` recebe uma função de avaliação. O algoritmo de seleção e reprodução pode trabalhar com outro critério sem alterar seus operadores. |
| Dados declarativos e imutáveis | `mare/missions.py` concentra as três cartas e os prazos. `Mission` e `Voyage` são registros imutáveis, e cada cromossomo é uma tupla. Criar um filho preserva os pais. |
| Controle de estados | A partida passa por planejamento, navegação e resultado. A largada exige cinco chamadas e a ordem fica definida durante a viagem. A pausa interrompe o relógio dos dois barcos. |
| Apresentação isolada | `mare/chart.py` desenha a geografia e os trajetos. `mare/interface.py` converte eventos de mouse e teclado em ações e ajusta as coordenadas ao redimensionar a janela. |
| Reprodutibilidade | O piloto usa um gerador pseudoaleatório próprio e sementes fixas por carta. A decoração usa outro gerador. Alterar o desenho das árvores preserva o resultado da evolução. |

## Testes e verificação da qualidade

**Resultado da execução no ambiente validado: 18 testes aprovados.** A suíte usa `unittest`, da biblioteca padrão. Com o ambiente virtual criado, execute na pasta do jogo:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

No Linux ou macOS, substitua o executável do comando por `.venv/bin/python`. Os testes gráficos selecionam o driver de vídeo virtual do SDL e exercitam a interface sem abrir uma janela visível.

| Área | Evidência e falhas que os testes detectam |
| --- | --- |
| A* e integridade das cartas | Uma busca em largura independente calcula a distância de referência para os 45 pares das três cartas. Os testes comparam os comprimentos e verificam início, fim, passos ortogonais, obstáculos e trajetos inversos. Também cobrem origem igual ao destino, ponto bloqueado, coordenada externa e carta desconectada. |
| Operadores genéticos | As 120 permutações das cinco chamadas entram no teste de cruzamento e mutação. O teste verifica a preservação dos genes e a troca de duas posições. Outros casos conferem população constante, elitismo, limite de gerações e reprodução do histórico com a mesma semente. |
| Regras e relógio | Um mapa linear com tempos conhecidos permite confirmar chegada no prazo exato, atraso, passagem sem atendimento e retorno ao porto. Há testes de edição, bloqueio de partida incompleta, pausa, aceleração, vitória, empate e derrota. |
| Integração e interface | A suíte seleciona equipes pelo mapa, pela lista e pelo teclado, desenha as três fases, repete uma derrota e conclui a campanha. Exercita também a conversão de coordenadas em uma janela com margens e a inicialização, renderização e saída pelo laço principal do Pygame. |

### Qualidade das soluções encontradas

Com cinco equipes, é viável enumerar **5! = 120 ordens** para conhecer a melhor solução de cada carta. Essa enumeração serviu de referência para a avaliação. Durante a partida, o piloto usa o algoritmo genético. Cada célula da tabela informa **equipes salvas / duração total em minutos**.

| Operação | Melhor da geração inicial | Melhor da geração 35 | Ótimo por enumeração |
| --- | ---: | ---: | ---: |
| Canal das Garças | 4 / 74 | 5 / 66 | 5 / 62 |
| Estreito da Vigia | 4 / 78 | 5 / 56 | 5 / 56 |
| Baía do Faroleiro | 4 / 72 | 5 / 62 | 5 / 62 |

Na primeira carta, o piloto consegue salvar uma equipe adicional e reduzir a viagem em oito minutos ao longo da evolução. Ainda sobra uma margem de quatro minutos para o jogador superá-lo. Nas outras duas cartas, o piloto alcançou o ótimo com as sementes da campanha. O primeiro caso demonstra por que encerrar a busca após um número fixo de gerações pode produzir uma solução subótima.

A verificação também incluiu análise estática com Ruff e inspeção das telas renderizadas de planejamento, navegação e resultado. Os resultados de jogabilidade se referem às três cartas e às sementes entregues. O equilíbrio da dificuldade para jogadores iniciantes ainda precisa de avaliação com pessoas.

## Escolha de linguagem e framework

**Python com Pygame** atende à tecnologia pedida e permite inspecionar os dois algoritmos diretamente no código. A biblioteca padrão fornece fila de prioridade, aleatoriedade controlada e testes. O Pygame oferece desenho 2D, eventos, janela e temporização. Neste projeto, isso permite vincular cada passo do caminho a uma posição visível do barco e executar os testes de lógica separadamente da renderização. [Documentação do Pygame](https://www.pygame.org/docs/) · [Referência do unittest](https://docs.python.org/3/library/unittest.html)

| Alternativa | Quando faria sentido neste jogo |
| --- | --- |
| Godot com GDScript | O editor de cenas facilitaria ampliar a campanha com mapas e animações criados por designers. O motor oferece AStarGrid2D para navegação em grades. Para uma avaliação acadêmica da implementação do A*, seria preciso decidir se o exercício aceitaria esse componente pronto. [Documentação do Godot](https://docs.godotengine.org/en/stable/classes/class_astargrid2d.html) |
| JavaScript com Canvas 2D | Permitiria distribuir a atividade por um endereço web e desenhar a carta no navegador. A migração exigiria portar a lógica e adaptar entrada e testes ao ambiente web. [Canvas API na MDN](https://developer.mozilla.org/en-US/docs/Web/API/Canvas_API) |
