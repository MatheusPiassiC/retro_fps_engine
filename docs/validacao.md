# Estratégia de validação e aprendizado

## 1. Estado e princípio

Este documento reúne verificações propostas e evidências de M0 e M1. A suíte contém testes comportamentais de mundo, sala e raios; ainda não há resultados de desempenho medidos. Cada teste deve dizer qual comportamento protege e por que o resultado esperado faz sentido.

Não se espera que o desenvolvedor já conheça computação gráfica. Antes de aceitar um teste, a implementação deverá vir acompanhada de uma explicação acessível e de um exemplo que possa ser conferido com desenho e contas simples.

## 2. Exemplo independente de raycasting

Considere esta sala, com índices de zero a quatro:

```text
11111
10001
10001
10001
11111
```

O centro `(2.5, 2.5)` fica no meio da sala. Um raio para leste tem direção `(1, 0)`. A parede à direita começa em `x = 4`; portanto, o percurso até ela mede `4 - 2.5 = 1.5`. O impacto pertence à célula `(4, 2)`.

Para oeste, norte e sul, a distância também é 1.5 nesta sala. Esses exemplos permitem conferir sinais, índices e direções sem depender de uma imagem renderizada.

O parâmetro de um raio não é sempre seu comprimento euclidiano: depende do tamanho de seu vetor de direção. Os testes explicitam essa convenção. Casos diagonais que atingem exatamente um canto seguem a prioridade de x documentada na seção 13.

## 3. Casos por componente

| Componente | Verificações | Razão |
|---|---|---|
| Mundo | Dimensões, consultas e limites | Evitar trocar linha e coluna e acessar índices indevidos |
| Carregador | Exemplos válidos, sintaxe inválida, bordas abertas, NaN, infinito e spawn sem espaço | Impedir sessões com dados inconsistentes |
| DDA | Quatro direções, componente nula, direção negativa, canto, raio nulo e limite | Conferir percurso e término |
| Projeção | Dobrar profundidade reduz altura à metade antes do recorte | Conferir a relação inversa entre distância e tamanho aparente |
| Movimento | Intervalos distintos com mesmo tempo total, abaixo do limite | Conferir unidades e integração de velocidade |
| Colisão | Parede frontal, canto, deslizamento, contato e grande deslocamento | Conferir volume e evitar atravessamentos |
| Integração | Arquivo para mundo, início válido, comandos e sessão | Conferir contratos entre componentes |

Usar tolerâncias explícitas para números reais. Não exigir igualdade exata quando houver arredondamento. Preparar pequenos casos com resultados conhecidos, evitando gerar o resultado esperado com o mesmo algoritmo sob teste.

## 4. Inspeção visual

Conferir sala frontal, corredor, rotação, aproximação de paredes e navegação junto a cantos. Verificar que paredes correspondem ao mapa e que uma parede plana não parece curvada por erro de profundidade.

Testes matemáticos e inspeção visual se complementam. Testes gráficos automatizados por comparação de imagens ficam adiados até haver necessidade concreta.

## 5. Evidências por marco

Ao concluir um marco, acrescentar uma entrada com:

- Código local da tarefa (por exemplo, M0-2), branch ou PR quando disponíveis, e comando ou procedimento executado.
- Ambiente e configuração relevantes.
- Resultado esperado e observado.
- Explicação do resultado e limitações encontradas.

Se houver medição de FPS, registrar resolução interna, mapa, máquina e forma de medição. Uma medida isolada não comprova desempenho em todas as situações.

## 6. Comandos planejados

Após preparar o ambiente conforme o README:

```sh
python -m pytest
python -m ruff check .
python -m ruff format --check .
```

A pasta `tests/` contém os primeiros testes comportamentais, introduzidos em M1-1. Os registros de M0 preservam o resultado histórico de ausência de testes; as evidências de mundo, sala e raios estão nas seções 10 a 14.

## 7. M0-2 — Versões do ambiente

- **Tarefa:** M0-2 — registrar versões efetivamente verificadas e instruções de reprodução.
- **Branch:** `chore/m0-2-document-verified-environment`.
- **Ambiente observado:** Pop!_OS 24.04 LTS, x86_64, kernel Linux `7.2.6-76070206-generic`, glibc 2.39, Python 3.12.3 e pip 24.0, no ambiente virtual `.venv`.
- **Procedimento:** leitura de `/etc/os-release`, consulta a `sys.version` e `platform.platform()`, execução de `python -m pip --version` e `python -m pip freeze --exclude-editable` usando o Python da `.venv`.
- **Resultado esperado:** o arquivo de versões corresponde às dependências instaladas, sem incluir o caminho do projeto editável.
- **Resultado observado:** o conteúdo de `requirements-dev.txt`, criado pelo desenvolvedor, coincide com a saída de `pip freeze --exclude-editable`.

| Pacote | Versão instalada |
|---|---|
| iniconfig | 2.3.1 |
| packaging | 26.3 |
| pluggy | 1.7.0 |
| pygame | 2.6.1 |
| Pygments | 2.21.0 |
| pytest | 9.2.0 |
| ruff | 0.17.5 |

As instruções de instalação com essas versões estão no README. O arquivo de versões é uma fotografia do ambiente existente; não fixa o interpretador, o sistema operacional ou todas as ferramentas de construção do pacote.

**Limitações:** por decisão do desenvolvedor, não foi criada outra `.venv` nem repetida a instalação em ambiente novo nesta tarefa. A conferência de versões não comprova compatibilidade com outras máquinas ou funcionamento da engine. Não foram executados pytest, Ruff ou `pip check` nesta atualização documental, e não são atribuídos resultados a esses comandos neste registro. A instalação em ambiente limpo foi conferida posteriormente, no fechamento de M7. [Validação de M7-5](#40-m7-4-e-m7-5--teto-e-validação-dos-materiais)

## 8. M0-3 — Ciclo inicial da janela

- **Branch:** `feat/m0-3-create-pygame-window`.
- **Implementação:** `engine.run()` abre a janela e encerra com Escape ou `QUIT`; `finally` libera os recursos mesmo após erro na abertura.
- **Ambiente:** Python 3.12.3, Pygame 2.6.1, SDL 2.28.4, com `SDL_VIDEODRIVER=dummy` na verificação automatizada pontual.
- **Procedimento automatizado:** script pontual executando o loop real, publicando na fila do Pygame, separadamente, um evento `QUIT` e um `KEYDOWN` com Escape logo após criar o display. Após cada retorno, verificou-se `pygame.display.get_init() == False`. Uma terceira execução simulou erro em `set_mode` e verificou propagação do erro e desinicialização do display.
- **Resultado esperado e observado:** as duas solicitações encerram o loop e liberam o display; a falha simulada também libera o display. Esses casos conferem comportamento de encerramento sem depender de imports ou sintaxe apenas.
- **Suíte:** `python -m pytest` não coletou testes e retornou código 5; o script pontual não integra a suíte.
- **Verificações estáticas:** `python -m ruff check .`, `python -m ruff format --check .` e `git diff --check` passaram, usando o Python da `.venv` para o Ruff.
- **Limitação:** o driver dummy não apresenta uma janela real. A conferência visual foi realizada separadamente pelo desenvolvedor, que confirmou sua conclusão. Esse relato complementa a verificação automatizada; não foi observado diretamente pela IA.

### Procedimento de conferência manual

1. Ativar a `.venv` e executar `python -m retro_fps` em uma sessão gráfica.
2. Conferir título e janela de 640 × 480 pixels; mover a janela e verificar que responde ao sistema.
3. Pressionar Escape: esperar fechamento e retorno ao terminal sem traceback.
4. Executar novamente e clicar no botão de fechar: esperar o mesmo resultado.
5. Registrar os resultados observados.

**Resultado informado pelo desenvolvedor:** a janela abriu preta e pôde ser fechada; após a explicação do código e do procedimento acima, o desenvolvedor confirmou que realizou a validação visual e solicitou a conclusão da tarefa. M0-3 concluído com base nessa confirmação e nas verificações automatizadas registradas acima.

Ainda não há desenho explícito de cor sólida ou mapa nesta etapa. Esses elementos não são critérios desta conferência.

## 9. M0-4 e M0-5 — Tempo, desenho e configuração

- **Branch:** `feat/m0-4-5-add-frame-timing-and-window-config`.
- **M0-4 implementado:** conversão de milissegundos para segundos, exibição do intervalo no título e apresentação da superfície preenchida com cor sólida.
- **M0-5 implementado:** `WindowConfig` concentra dimensões, título, limite de frequência e cor, com validação antes de abrir a janela.
- **Verificação pontual:** script com `SDL_VIDEODRIVER=dummy` executou o loop com configuração padrão (640 × 480, azul, limite 60) e alternativa (320 × 240, vermelho, limite 30). Foram conferidos tamanho e pixels no canto superior esquerdo, centro e canto inferior direito da superfície no momento da apresentação.
- **Tempo esperado e observado:** relógio controlado retornando 20 ms produziu `dt: 0.020 s` no título, pois um segundo tem 1000 ms. Esse caso confere a conversão; não mede a precisão do relógio real nem o desempenho.
- **Encerramento:** após um quadro, eventos reais de `QUIT` e Escape foram publicados na fila nas duas execuções, respectivamente; ambas retornaram e desinicializaram o display, sem apresentar um segundo quadro.
- **Configuração inválida:** largura zero, altura negativa, limite zero, canal de cor 256 e cor com dois canais foram rejeitados com `ValueError`, sem inicializar o display.
- **Suíte:** pytest continua sem testes coletados (código 5); as verificações acima são scripts pontuais, não testes incorporados à suíte.
- **Limitação:** driver dummy não comprova aparência ou comportamento do gerenciador de janelas. A conferência visual foi realizada separadamente pelo desenvolvedor, que confirmou sua conclusão; não foi observada diretamente pela IA.

### Procedimento de conferência manual

1. Executar `python -m retro_fps` com a `.venv` ativa: esperar fundo azul uniforme e título com `dt` em segundos.
2. Observar o intervalo por alguns segundos: perto do limite 60, valores na ordem de 0.016 s são plausíveis, mas não exigir valor constante ou exato.
3. Repetir fechamento com Escape e pelo botão da janela.
4. Executar o exemplo de configuração alternativa do README: esperar janela de 800 × 600, fundo avermelhado e limite 30, sem exigir taxa exata.
5. Registrar os resultados por tarefa antes de concluir M0-4, M0-5 e o marco M0.

- **Conferências finais desta entrega:** `run()` sem argumentos também foi executado com relógio real e driver dummy, conferindo tamanho, cor padrão, título em segundos e liberação do display. `python -m ruff check .`, `python -m ruff format --check .` e `git diff --check` passaram.

**Conclusão informada pelo desenvolvedor:** após a explicação do loop, da configuração, das anotações e da dataclass, o desenvolvedor confirmou ter realizado a validação visual da entrega conjunta. M0-4 e M0-5 concluídos com base nessa confirmação e nas verificações pontuais acima. Não foram fornecidas novas medições de desempenho.

**Conclusão de M0:** pacote instalado no ambiente atual, versões registradas, janela com eventos de encerramento, intervalo em segundos, cor sólida e configuração inicial implementados. As verificações estáticas passaram; pytest executa, mas ainda não coleta testes (código 5). A instalação em ambiente limpo não foi repetida, conforme decisão registrada em M0-2. O encerramento do marco não representa validação dos algoritmos futuros da engine nem integração automática da branch.


## 10. M1-1 — Representação do mundo e consulta de células

- **Branch:** `feat/m1-1-add-world-cell-queries`, criada a partir de `origin/main` após buscar a conclusão de M0 e a tag `M0`.
- **Implementação:** `World` em `retro_fps.world`, com grade imutável, dimensões e consultas. O [contrato implementado](arquitetura.md#11-mundo-implementado-em-m1-1) distingue acesso à célula de consulta de solidez fora dos limites.
- **Ambiente automatizado:** Python 3.12.3 e pytest 9.2.0 da `.venv` existente.
- **Validação automatizada:** `.venv/bin/python -m pytest` aprovou 20 casos em `tests/test_world.py`; `.venv/bin/python -m ruff check .`, `.venv/bin/python -m ruff format --check .` e `git diff --check` passaram. A primeira conferência de formatação pediu uma quebra de linha, aplicada antes da repetição bem-sucedida.

### Exemplos e resultados esperados

A grade retangular abaixo tem três colunas e duas linhas:

```text
010
001
```

Assim, largura e altura devem ser 3 e 2. A célula `(1, 0)` é parede, enquanto `(0, 1)` é livre: resultados diferentes ajudam a detectar troca entre linha e coluna. A última célula `(2, 1)` também é parede.

Os testes conferem ainda:

- **Quatro limites:** `(-1, 0)`, `(0, -1)`, `(3, 0)` e `(0, 2)` ficam fora de uma grade 3 × 2. `contains` retorna falso, `is_solid` retorna verdadeiro e `cell_at` lança `IndexError`. Os negativos não podem acessar o lado oposto da grade.
- **Cópia e imutabilidade:** após construir o mundo com `[[0, 1]]`, alterar a lista original e acrescentar uma linha não muda `((0, 1),)` no mundo. Alterar a tupla ou substituir o atributo é rejeitado.
- **Grades inválidas:** nove casos cobrem ausência de células, linhas irregulares, valores fora de 0/1 e tipos inadequados. Todos devem causar `ValueError`.
- **Índices inválidos:** quatro pares com números reais, booleano ou texto devem causar `TypeError` em todas as consultas, sem conversão implícita.
- **Grade mínima em memória:** uma única célula livre é aceita; regras de mapas externos pertencem a M4.

### Conferência manual e aprovação

O procedimento sugerido foi criar `World([[0, 1, 0], [0, 0, 1]])` no interpretador e conferir dimensões `(3, 2)`, células `(1, 0) == 1` e `(0, 1) == 0`, ausência de `(-1, 0)`, solidez externa e `IndexError` no acesso direto externo.

**Resultado informado pelo desenvolvedor:** aprovou o código, confirmou ter testado o procedimento sugerido e também executado os testes com pytest. Esse relato foi recebido separadamente da execução automatizada pela IA; a conferência manual não foi observada diretamente pela IA e não exigia janela.

**Conclusão:** M1-1 concluída com implementação, testes automatizados e aprovação do desenvolvedor. M1 permanece em andamento. Sala padrão, raycasting, colisões, carregador e renderização não foram implementados nem validados nesta tarefa. Integração por PR permanece uma etapa separada.


## 11. M1-2 — Sala temporária em memória

- **Branch:** `feat/m1-2-add-temporary-study-room`.
- **Implementação:** `create_study_world()` constrói um `World` com a sala 5 × 5 do exemplo da seção 2, sem janela ou leitura de arquivo.
- **Resultados esperados, explicados antes da implementação:** cinco linhas de cinco células; 16 paredes (cinco na linha superior, cinco na inferior e seis nas laterais intermediárias); nove células livres (interior 3 × 3). A célula `(0, 2)` é parede, `(2, 2)` é livre e `(4, 2)` é parede.
- **Validação automatizada pela IA:** três testes novos em `tests/test_study_world.py` conferem dimensões, cada célula da borda e cada célula do interior. Os 23 casos da suíte passaram com Python 3.12.3 e pytest 9.2.0 da `.venv`. Também passaram Ruff, conferência de formatação e `git diff --check`.
- **Comandos executados:** `.venv/bin/python -m pytest`, `.venv/bin/python -m ruff check .`, `.venv/bin/python -m ruff format --check .` e `git diff --check`.
- **Conferência manual sugerida:** importar `create_study_world`, imprimir cada linha como uma sequência de 0/1, comparar com o desenho da seção 2 e consultar dimensões, borda esquerda, centro e borda direita. Resultados esperados: `(5, 5)`, `1`, `0` e `1`, respectivamente.
- **Aprovação do desenvolvedor:** após receber a implementação, os resultados automatizados e o procedimento manual, respondeu “Aprovado, pode atualizar a documentação”. A aprovação foi explícita; não houve relato detalhado dos resultados manuais nem de execução própria do pytest nesta tarefa. Esses passos não são apresentados como observados pela IA.
- **Conclusão:** M1-2 concluída com testes automatizados e aprovação do desenvolvedor; M1 continua em andamento. Raycasting, carregamento e apresentação gráfica do mapa não fazem parte desta entrega. Integração por PR permanece separada.


## 12. M1-3 e M1-4 — Percurso de raios

- **Branch:** `feat/m1-3-4-5-add-grid-raycasting`; primeira etapa, aprovada antes de iniciar M1-5.
- **Implementação:** DDA, `RayHit`, componentes nulas, direções negativas, saída sem impacto e validação de origem/direção.
- **Resultados independentes:** na sala 5 × 5, origem `(2.5, 2.5)`, leste/oeste/sul/norte atingem respectivamente `(4, 2)`, `(0, 2)`, `(2, 4)` e `(2, 0)`, com parâmetro `1.5`. A face da parede oeste fica em `x=1`, não em `x=0`. Direção `(2, 0)` chega a `x=4` com parâmetro `0.75`. Direção `(1, 0.5)` chega com `t=1.5` a `(4, 3.25)`, célula `(4, 3)`.
- **Automação pela IA:** 32 novos casos verificam os exemplos, quatro saídas em mapa aberto, parede interna, origem em fronteira, direção nula, origem inválida e coordenadas não finitas. Os 55 casos totais passaram com `.venv/bin/python -m pytest`; Ruff, formatação e `git diff --check` também passaram. Ambiente: Python 3.12.3, pytest 9.2.0.
- **Conferência sugerida:** executar no interpretador os raios para leste, oeste, direção `(2, 0)`, saída de mapa aberto e direção nula, comparando `RayHit`, `None` e `ValueError` com os exemplos explicados.
- **Aprovação:** o desenvolvedor respondeu “Eu aprovo, podemos ir para a próxima etapa”. Não houve relato detalhado da execução manual nesta etapa; a aprovação não é registrada como observação direta de testes manuais pela IA.
- **Limites:** M1-5 ainda será consolidada e revisada separadamente. Não há renderização ou colisões; M1-6 e o marco M1 não estão concluídos.


## 13. M1-5 — Cantos e limite de avanços

- **Branch:** `feat/m1-3-4-5-add-grid-raycasting`; segunda etapa, após aprovação e commit `b7c20aa` de M1-3/M1-4.
- **Implementação:** prioridade de x em empate exato consolidada por testes; percurso limitado a largura + altura avanços, com `RuntimeError` para esgotamento inesperado. Não há tolerância para transformar quase empates em empates.
- **Exemplo explicado antes da implementação:** origem `(2.5, 2.5)`, direção `(1, 1)`, sala 5 × 5. Em `t=0.5`, consulta `(3, 2)` e depois `(3, 3)` no mesmo parâmetro. Em `t=1.5`, retorna parede `(4, 3)`, lado `"x"`, ponto geométrico `(4, 4)`.
- **Consequência da política:** partindo de `(0.5, 0.5)` em direção `(1, 1)`, uma parede em `(1, 0)` é atingida por x em `t=0.5`; se apenas `(1, 1)` for parede, é atingida por y no mesmo parâmetro. Uma parede apenas em `(0, 1)` não é consultada; numa grade 3 × 3 sem outras paredes, o retorno é `None`.
- **Automação pela IA:** 39 novos casos cobrem quatro quadrantes em cantos, as três disposições de parede acima, dois quase empates e 30 combinações de direções e grades abertas (1 × 1, 1 × 40, 40 × 1, 2 × 40 e 40 × 2). Essas saídas ocorrem dentro do orçamento, sem `RuntimeError`. O ramo de falha interna não foi forçado por simulação.
- **Resultado:** `.venv/bin/python -m pytest` aprovou os 94 casos totais com Python 3.12.3 e pytest 9.2.0. Ruff passou; a primeira conferência de formatação pediu uma quebra de linha em teste, aplicada antes de repetir Ruff, formatação e `git diff --check`, todos aprovados.
- **Conferência manual sugerida:** executar os dois exemplos apresentados ao desenvolvedor: diagonal da sala, esperando `RayHit(4, 3, 'x', 1.5)`, e grade aberta com parede apenas na lateral não visitada, esperando `None`.
- **Aprovação:** após receber explicação, exemplos e resultados, o desenvolvedor respondeu “Aprovado!”. Não houve relato detalhado da execução manual; aprovação explícita e resultados automatizados permanecem evidências distintas.
- **Conclusão:** M1-5 concluída. M1-6 e o encerramento de M1 permanecem pendentes; integração por PR é separada. Esta entrega não valida renderização ou colisões.

## 14. M1-6 — Revisão dos testes e explicação do percurso

**Estado:** M1-6 concluída, com testes automatizados aprovados, explicação do percurso e validação confirmada pelo desenvolvedor.

**Branch:** `test/m1-6-review-raycasting-cases`, a partir da `main` com M1-3/M1-4/M1-5 integradas.

### Percurso conferível sem executar o algoritmo

Na sala da seção 2, a origem `(2.5, 2.5)` está na célula `(2, 2)`. Para direção `(1, 0)`, a equação é `x = 2.5 + t`, `y = 2.5`. Cada nova fronteira vertical está uma unidade adiante; não há cruzamentos horizontais.

| Passo | Fronteira | Conta para t | Célula consultada | Resultado |
|---|---|---|---|---|
| Início | Nenhuma | 0 | `(2, 2)` | Livre |
| 1 | `x=3` | `3 - 2.5 = 0.5` | `(3, 2)` | Livre |
| 2 | `x=4` | `4 - 2.5 = 1.5` | `(4, 2)` | Parede; lado `"x"` |

O retorno deve ser `RayHit(4, 2, 'x', 1.5)`. Para direção `(2, 0)`, a equação muda para `x = 2.5 + 2t`; chegar a `x=4` exige `t=0.75`. O ponto de impacto continua igual. As contas não dependem da implementação do DDA.

### Complementos desta revisão

Sala retangular de largura 7 e altura 5:

```text
1111111
1000001
1000001
1000001
1111111
```

A origem `(3.5, 2.5)` e as direções `(±0.5, ±1)` atingem faces horizontais em `t=1.5`: ao sul, `y=4`; ao norte, `y=1`, face inferior das células da linha 0. O impacto em x é `3.5 ± 0.75`: coluna 4 ou 2. Quatro novos casos conferem célula, lado `"y"` e parâmetro. Esses exemplos foram explicados antes de escrever os testes.

Seis novos casos ampliam as saídas em mapas abertos para uma grade 40 × 40. Na diagonal `(1, 1)` partindo de `(0.5, 0.5)`, são 39 pares de avanços internos e mais um avanço em x para sair: 79, dentro do orçamento 80. O teste confere a saída sem erro; não instrumenta nem conta os avanços internos.

### Evidências e limites

- `.venv/bin/python -m pytest`: 104 casos aprovados (81 de raios, 20 de mundo e três de sala), com Python 3.12.3 e pytest 9.2.0.
- `.venv/bin/python -m ruff check .`, `.venv/bin/python -m ruff format --check .` e `git diff --check`: aprovados.
- Os testes anteriores cobrem direções cardinais, componentes nulas, sinais negativos, saída, raio nulo, origem inválida, fronteiras e cantos. As seções 10 a 13 preservam exemplos e resultados históricos.
- Nenhum algoritmo foi alterado nesta tarefa. Os testes usam geometrias pequenas e valores calculados por equações, sem gerar a resposta esperada pelo DDA.
- Não foi simulada a falha interna de esgotamento do orçamento. Não há medição de desempenho, validação de renderização ou promessa de precisão para escalas numéricas extremas de ponto flutuante.
- **Validação pelo desenvolvedor:** após receber os resultados, a explicação e o procedimento de conferência, confirmou “Está validado, pode prosseguir”. A confirmação é registrada separadamente da execução automatizada pela IA; não foram relatadas saídas detalhadas nem uma explicação com palavras próprias. Não foi necessária inspeção gráfica.


### Encerramento de M1

Os critérios do roadmap foram conferidos: raio para leste com impacto em `x=4` e parâmetro `1.5`, quatro direções cardinais, rejeição do raio nulo e término dos casos de canto segundo a política documentada. A sala em memória, consultas de mundo, saída da grade e orçamento de avanços também têm cobertura. Os resultados foram acompanhados de desenhos, contas independentes e explicação passo a passo.

Com a validação final do desenvolvedor, M1 está concluído no ambiente atual. Integração de M1-6 por PR e eventual tag são etapas separadas. Renderização, movimento, colisões e carregamento de arquivos permanecem para os marcos seguintes.


## 15. M2-1 — Geometria da câmera

- **Branch:** `feat/m2-1-2-3-add-camera-column-rays`, criada após atualizar a main com M1-6 integrada e tag `M1`.
- **Exemplos explicados antes do código:** para leste, direção `(1, 0)` e plano para sul; para sul, direção `(0, 1)` e plano para oeste. Em campo de visão de 90 graus, o comprimento do plano é 1; no padrão 60 graus, é `1/sqrt(3)`.
- **Automação:** 24 novos casos verificam quatro direções cardinais, orientação do plano, direção unitária, perpendicularidade, comprimento do plano, normalização, valores inválidos e imutabilidade. Tolerâncias de `1e-12` para resultados trigonométricos. Negativo próximo de zero também verifica que o resto arredondado a `2*pi` é representado como zero.
- **Resultados:** 128 casos totais aprovados com `.venv/bin/python -m pytest`; Ruff, formatação e `git diff --check` aprovados. Ambiente: Python 3.12.3, pytest 9.2.0.
- **Conferência sugerida:** construir câmeras para leste e sul, comparar os vetores, normalizar -90 graus e verificar rejeição de campo de visão igual a pi. Não exige janela.
- **Aprovação:** após receber resultados e procedimento, o desenvolvedor pediu explicação de `@property`, implementação e interação com o projeto. A explicação foi fornecida; respondeu “Entendido” e autorizou continuar. Não relatou saídas manuais detalhadas.
- **Limites:** esta etapa não gera raios por coluna, não desenha nem move jogador. M2 permanece em andamento.


## 16. M2-2 e M2-3 — Raios pelos centros das colunas

- **Branch:** `feat/m2-1-2-3-add-camera-column-rays`; segunda etapa, após aprovação e commit `7f47d05` de M2-1.
- **Exemplos explicados antes do código:** olhando para leste com campo de visão de 90 graus, três colunas usam posições laterais `-2/3`, `0`, `2/3`, produzindo direções `(1, u)`. Quatro colunas usam `-0.75`, `-0.25`, `0.25`, `0.75`; nenhuma aponta exatamente para o centro.
- **Resultados independentes:** na sala 5 × 5, origem `(2.5, 2.5)`, os três raios atingem `x=4` com parâmetro `1.5`. As coordenadas y são `1.5`, `2.5` e `3.5`, portanto células `(4, 1)`, `(4, 2)` e `(4, 3)`, lado x. O raio lateral mede `sqrt(13)/3`, maior que 1, mas sua componente frontal continua sendo 1. Isso verifica que a direção não foi normalizada e que o DDA fornece profundidade frontal constante.
- **Automação:** 22 casos novos cobrem coluna única, centros e simetria com larguras par e ímpar, rotação, comprimento e componente frontal, integração com DDA e entradas inválidas. Tolerâncias de `1e-12` para resultados reais.
- **Resultados:** `.venv/bin/python -m pytest` aprovou os 150 casos totais (46 de câmera, 81 de raios, 20 de mundo e três de sala). Ruff passou; após ajuste de formatação de um teste, Ruff, formatação e `git diff --check` passaram. Ambiente: Python 3.12.3 e pytest 9.2.0.
- **Conferência sugerida:** gerar as três direções no interpretador, lançá-las com `cast_ray` na sala e comparar direções, células, lado e parâmetro com a tabela apresentada ao desenvolvedor. Não exige janela.
- **Validação do desenvolvedor:** após receber os resultados e o procedimento, confirmou “Considere validado, pode prosseguir”. A confirmação é registrada separadamente da execução automatizada pela IA; não foram relatadas saídas manuais detalhadas.
- **Conclusão:** M2-2/M2-3 concluídas; M2 continua em andamento, com projeção, desenho e conferência visual pendentes. Integração por PR é uma etapa separada.


## 17. M2-4 — Projeção e recorte

- **Branch:** `feat/m2-4-5-render-static-perspective`; primeira etapa.
- **Exemplos prévios:** largura 320, FOV 90 graus, escala 160; profundidades 2 e 4 produzem alturas 80 e 40, com intervalos `(60, 140)` e `(80, 120)` numa imagem de altura 200. Profundidade zero usa o mínimo de 0.000001 e resulta em recorte de tela inteira.
- **Automação:** 29 casos novos conferem alturas conhecidas, relação inversa com profundidade, proteção próxima de zero, arredondamento, recorte, altura zero e entradas inválidas. Os 179 casos totais passaram com `.venv/bin/python -m pytest`; Ruff, formatação e `git diff --check` passaram. Python 3.12.3, pytest 9.2.0.
- **Conferência sugerida:** executar no interpretador as contas de profundidades 2, 4 e zero e comparar alturas e intervalos acima. Não há janela nesta etapa.
- **Aprovação:** o desenvolvedor respondeu “EU aprovo, pode seguir” após receber os resultados e procedimento. Não foram relatadas saídas manuais detalhadas; aprovação e automação são evidências separadas.
- **Estado:** M2-4 concluída; desenho e validação visual permanecem em M2-5. M2 continua em andamento.


## 18. M2-5 — Primeira imagem em perspectiva

- **Branch:** `feat/m2-4-5-render-static-perspective`; segunda etapa, após aprovação e commit `c9e4f42` de M2-4.
- **Implementação:** desenho por colunas em superfície interna, cores por orientação, piso/teto sólidos, ampliação proporcional centralizada, cena opcional no executor e sala estática pelo comando principal.
- **Exemplos prévios:** cada coluna interna tem largura 1; a imagem 320 × 200 ocupa 640 × 400 na janela 640 × 480, deixando faixas de 40 pixels. Desenhar [top,bottom) exige altura `bottom-top`.
- **Testes de desenho:** cinco casos com superfícies reais verificam fundo sem impacto, faces x/y e alinhamento frontal, parede próxima e impacto de profundidade zero. Para largura 12, visão de 60 graus e profundidade 1.5, a altura é `4*sqrt(3)`, cerca de 6.928: em altura 10, ocupa [1,9). O resultado foi calculado independentemente do DDA.
- **Ajuste durante a verificação:** o exemplo inicial de visão de 90 graus produziu altura próxima de 4, ligeiramente maior por ponto flutuante; piso/teto matemáticos ampliaram o intervalo. O teste de pixels foi substituído por um exemplo distante de uma fronteira inteira, sem alterar o algoritmo. As contas de projeção continuam verificadas com tolerância explícita.
- **Testes de loop/configuração:** 17 casos cobrem cena e fundo sólido, encerramento com eventos reais de Escape/QUIT na fila após um quadro, liberação do display, tamanho interno, cores e faixas pretas, cenas incompletas e dimensões inválidas. O driver dummy não apresenta janela real.
- **Resultados automatizados:** 201 casos totais aprovados com Python 3.12.3 e pytest 9.2.0. Ruff, formatação e `git diff --check` aprovados após ajustes de formatação e uso de literais de dicionário nos testes.
- **Procedimento visual fornecido:** executar `python -m retro_fps`; conferir parede frontal alinhada, teto/piso, faixas pretas e encerramento. Repetir com `Camera(pi/4)` para observar o canto e as tonalidades diferentes das faces.
- **Conferência pelo desenvolvedor:** após receber o procedimento, confirmou “Funcionou. Pode seguir”. Essa confirmação da execução real é separada dos testes com driver dummy; não foi observada diretamente pela IA nem constitui medição de desempenho.
- **Conclusão:** M2-5 concluída com conferência visual confirmada. M2 permanece em andamento até M2-6; integração por PR é separada. Ainda não há movimento, colisões ou carregamento de mapas.

## 19. M2-6 — Comparação controlada de sala e corredor

**Branch:** `test/m2-6-validate-room-and-corridor`, criada a partir da main com M2-4/M2-5 integradas.

**Estado:** M2-6 concluída com testes automatizados e comparação visual das quatro cenas confirmada pelo desenvolvedor.

### Geometria e contas anteriores aos testes

A sala permanece 5 × 5. O novo `create_study_corridor()` retorna um mundo 9 × 5, temporário e em memória:

```text
111111111
100000001
100000001
100000001
111111111
```

Todas as cenas usam `Camera(0)`, olhando para leste com visão de 60 graus. Na sala, origem `(2.5, 2.5)`, a face frontal fica em x=4, profundidade 1.5. No corredor, a face fica em x=8: origem `(2.5, 2.5)` dá profundidade 5.5; origem `(5.25, 2.5)` dá 2.75. A profundidade cai pela metade e a altura não arredondada dobra. A relação se aplica à face frontal; raios laterais podem atingir outras paredes.

Para largura interna 32, a escala é `16*sqrt(3)`. Numa imagem 32 × 24:

| Cena | Profundidade frontal | Altura aproximada | Intervalo após arredondamento |
|---|---|---|---|
| Sala | 1.5 | 18.475 | [2,22) |
| Corredor distante | 5.5 | 5.039 | [9,15) |
| Corredor próximo | 2.75 | 10.077 | [6,18) |

Na sala, todos os raios atingem a face frontal. No corredor, as colunas centrais atingem o fundo e as extremas atingem faces y. Na coluna extrema da imagem 32 × 24, a altura da parede lateral é `31/3`, cerca de 10.333: intervalo [6,18), mais alto e mais escuro que o fundo distante.

### Evidências automatizadas

Oito novos casos em `tests/test_perspective_scenarios.py` conferem geometria do corredor, pixels da sala inteira, dois raios centrais com profundidades conhecidas, alturas antes do arredondamento, pixels do fundo nas duas posições, laterais e recorte muito próximo da parede. Os testes reutilizam os componentes implementados; os resultados esperados vêm das contas acima, sem executar um segundo DDA para produzi-los.

`.venv/bin/python -m pytest`: 209 casos aprovados, com Python 3.12.3 e pytest 9.2.0. Ruff, formatação e `git diff --check` passaram. Nenhum algoritmo de câmera, DDA ou projeção foi alterado. Testes de pixels não comprovam por si só aparência na janela real ou desempenho.

### Procedimento de conferência visual

Com a `.venv` ativa, abrir `python` e executar:

```python
from retro_fps.camera import Camera
from retro_fps.engine import run
from retro_fps.study_world import create_study_world, create_study_corridor

run(world=create_study_world(), origin=(2.5, 2.5), camera=Camera(0))
run(world=create_study_corridor(), origin=(2.5, 2.5), camera=Camera(0))
run(world=create_study_corridor(), origin=(5.25, 2.5), camera=Camera(0))
run(world=create_study_corridor(), origin=(7.9999999, 2.5), camera=Camera(0))
```

Cada chamada bloqueia até fechar sua janela; depois apresenta a próxima. Comparar:

1. Sala: parede frontal com topo/base horizontais, piso e teto visíveis.
2. Corredor distante: fundo menor que na sala; laterais escuras crescendo em direção às bordas, sem curvar a face frontal plana.
3. Corredor próximo: fundo aproximadamente duas vezes mais alto que no corredor distante, considerando arredondamento de pixels.
4. Muito próximo: parede ocupa toda a área da imagem, mantendo as faixas pretas de apresentação, e a janela continua encerrando normalmente.

Informar se as quatro cenas correspondem ao esperado. Não há movimento nesta etapa; a comparação muda a origem entre execuções. M2-6 não acrescenta carregador de arquivos nem seleção de cenário ao comando principal.


### Confirmação e encerramento de M2

Após receber o procedimento, o desenvolvedor confirmou que todos os testes funcionaram e relatou ter visto o resultado funcionando. Essa confirmação da conferência das quatro cenas é distinta dos 209 casos automatizados executados pela IA; a janela real não foi observada diretamente pela IA.

Os critérios do roadmap foram conferidos: face frontal plana alinhada, parede distante menor, metade da altura não arredondada ao dobrar a profundidade e recorte seguro perto da parede. A sala e o corredor foram comparados com contas e imagens, sem correção adicional de fish-eye. M2 está concluído no ambiente atual. Integração por PR e eventual tag são etapas separadas; nenhuma tag foi criada nesta tarefa. Movimento, colisões e carregamento permanecem fora desta entrega.


## 20. M3-1 — Estado do jogador e comandos lógicos

- **Branch:** `feat/m3-1-2-3-add-player-movement`; primeira entrega do grupo. Base: main em `55673d2`, contendo `5558bd7`, sincronizada com origin após fetch.
- **Conceitos prévios:** comando `(1, -1)` solicita avanço e giro à esquerda, sem executar movimento; ângulos separados por uma volta representam a mesma orientação.
- **Contas independentes:** -pi/2 + 2*pi = 3*pi/2; 5*pi/2 - 2*pi = pi/2. Três valores independentes em cada comando produzem nove combinações. Alterar a lista de posição após a construção não deve alterar o estado copiado.
- **Automação:** 42 novos casos verificam cópia, imutabilidade, normalização angular, coordenadas e ângulos não finitos, comandos padrão, nove combinações e rejeição de tipos/valores inválidos. Os 251 testes totais passaram; Ruff, formatação e `git diff --check` passaram.
- **Conferência sugerida:** construir jogador em `(2.5, 2.5)` com ângulo -pi/2 e imprimir estado e comandos padrão e `(1, -1)`. Esperado: posição preservada, ângulo aproximadamente 4.712389 e intenções preservadas. Não exige janela.
- **Validação do desenvolvedor:** confirmou “Pode seguir, está validado”, sem relatar saídas manuais específicas. Essa aprovação é distinta da automação.
- **Limites:** ainda sem cálculo de movimento, teclado, colisões ou alteração visual; M3 permanece em andamento.


## 21. M3-2/M3-3 — Movimento independente da janela

- **Branch:** `feat/m3-1-2-3-add-player-movement`; segunda entrega, após `fb2cfc9` de M3-1.
- **Contas prévias:** a 1 unidade/s, 0.1 s desloca 0.1 unidade. Partindo de `(2.5, 2.5)`, avanço para leste resulta em `(2.6, 2.5)` e para sul em `(2.5, 2.6)`. A pi/2 rad/s, 0.1 s gira pi/20 rad, ou 9 graus. Girar 90 graus à direita antes de avançar uma unidade leva de `(2.5, 2.5)` para `(2.5, 3.5)` quando o início olha para leste.
- **Automação:** 30 casos novos verificam cardinais, recuo, giro, ordem das operações, repouso, tempo zero, equivalência temporal no avanço reto/giro isolado, configuração e entradas inválidas. 281 testes totais aprovados; Ruff, formatação e `git diff --check` aprovados.
- **Conferência sugerida:** no interpretador, avançar por 0.1 s, girar por 0.1 s e imprimir o estado original para conferir sua preservação. Não há mudança visual nesta entrega.
- **Validação do desenvolvedor:** confirmou “Pode seguir, está validado também”, sem relatar saídas manuais específicas.
- **Limites:** teclado e ligação da câmera pendentes; sem colisões ou proteção para passos grandes. M3-3 concluída; M3-2 aguarda integração dos controles.


## 22. M3-2 — Teclado e câmera derivados do jogador

- **Branch:** `feat/m3-1-2-3-add-player-movement`; terceira entrega, após `d77651e`.
- **Contas independentes:** com intervalo controlado de 100 ms, velocidade linear 1 e angular 5*pi, cada quadro gira 90 graus e desloca 0.1 unidade na nova direção. Partindo de `(2.5, 2.5)` para leste, os dois quadros pressionados resultam em `(2.5, 2.6)` para sul e `(2.4, 2.6)` para oeste. Soltar mantém esse estado.
- **Automação anterior à conferência visual:** 15 casos novos de tradução de teclas, cancelamento, quadros consecutivos, liberação, origem/ângulo/FOV no renderizador, encerramento e parâmetros inválidos. 296 testes passaram; Ruff, formatação e diff passaram. Display dummy não comprova aparência real.
- **Procedimento visual:** executar `python -m retro_fps`; dar toques curtos em W/S e setas; conferir aproximação/afastamento, giro, parada ao soltar, cancelamento e encerramento. Evitar entrar em paredes.
- **Conferência do desenvolvedor:** confirmou “Está validado” e descreveu o movimento como semelhante a tanque. A IA não observou diretamente a janela; não foram relatados resultados individuais de cada item.
- **Estado:** primeiro grupo M3-1/M3-2/M3-3 concluído; M3 permanece em andamento, sem colisões ou navegação segura.

- **Conferência antes do commit:** com a edição local do desenvolvedor em `study_world.py` (célula `(1, 2)` transformada em parede), a suíte resultou em 289 aprovados e sete falhas que dependem da sala original. A edição foi preservada e excluída do commit. Em cópia temporária de código e testes, usando apenas a sala original obtida de HEAD, os 296 testes passaram. Ruff, formatação e diff passaram na árvore local.


## 23. M3-2 — Extensão lateral e diagonal

- **Branch:** `feat/m3-1-2-3-add-player-movement`; extensão solicitada após `79885ec`.
- **Contas independentes:** olhando para leste, direita é sul: D por 0.1 s a 1 unidade/s leva `(2.5, 2.5)` a `(2.5, 2.6)`. Para W+D, Pitágoras exige componentes iguais de 0.1/sqrt(2), aproximadamente 0.0707107: a soma dos quadrados é 0.01 e a distância total é 0.1. Ao olhar para sul, D leva para oeste. O ângulo não muda sem comando de giro.
- **Automação:** 43 casos adicionais (incluindo expansão das parametrizações) cobrem comandos laterais, domínio de valores, orientações, quatro diagonais, giro antes da diagonal, subdivisão temporal, tradução de A/D e cancelamentos. Integração confere W+D no desenho e parada ao soltar, com tempo controlado.
- **Resultados:** 339 casos aprovados em cópia temporária com sala original obtida de HEAD. Na árvore local: 332 aprovados e as mesmas sete falhas de geometria causadas pela parede editada pelo desenvolvedor. A edição permanece intacta. Ruff, formatação e `git diff --check` passaram.
- **Procedimento manual proposto:** executar `python -m retro_fps`; com toques curtos, verificar A/D sem giro, W+D e W+A, S+D e S+A, cancelamento A+D e parada ao soltar. Girar com uma seta e repetir A/D para conferir orientação relativa. Evitar paredes, especialmente a parede local na célula `(1, 2)`.
- **Conferência do desenvolvedor:** confirmou “Muito bem, está validado” após receber o procedimento. Não relatou resultados individuais; a IA não observou diretamente a janela.
- **Estado:** extensão concluída com implementação, automação e conferência manual confirmada. Sem colisões, limitação temporal ou subdivisão espacial.

- **Verificação final após aprovação:** `study_world.py` já não apresenta diferença local; a suíte foi executada diretamente na árvore de trabalho e os 339 casos passaram. Ruff, formatação e `git diff --check` também passaram. O registro anterior das sete falhas descreve a execução com a sala então editada.


## 24. M3-4 — Volume e consulta de ocupação

- **Branch:** `feat/m3-4-5-6-add-player-collision`, criada da main `3aeefb5`, sincronizada com origin e contendo o grupo anterior integrado pelo PR #12.
- **Exemplos prévios:** parede começa em x=4, raio 0.2. Centros x=3.7/3.8/3.9 deixam folga/tocam/sobrepõem: resultados True/False/False. No canto (2,2), centro (1.7,1.6) tem distância 0.5 pelo triângulo 3-4-5; raio 0.5 toca e bloqueia. Centro (1.6,1.6) está a sqrt(0.32)>0.5 e cabe.
- **Automação:** 28 novos casos, incluindo faces em ambos os sentidos, cantos, limites abertos, círculo grande, configuração e entradas inválidas; 367 testes totais aprovados. Ruff, formatação e diff aprovados.
- **Conferência sugerida:** consultar na sala posições (3.7,2.5), (3.8,2.5), (3.9,2.5), raio 0.2, sem janela.
- **Validação do desenvolvedor:** confirmou “Validado, pode seguir”; não relatou saídas individuais.
- **Limites:** a consulta não percorre deslocamento nem protege o loop. Resolução por eixos e passos grandes seguem em entregas separadas.


## 25. M3-5 — Resolução por eixos

- **Branch:** `feat/m3-4-5-6-add-player-collision`, após `4f91072`.
- **Exemplo prévio:** início `(3.75, 2.5)`, raio 0.2, deslocamento `(0.1, 0.1)`: x=3.85 sobreporia a parede em x=4, portanto x permanece 3.75; y avança para 2.6. Resultado `(3.75, 2.6)`.
- **Canto independente:** parede na célula (2,2), início (1.8,1.8). Após x até 1.9, distância ao canto sqrt(0.05)>0.2; tentar y até 1.9 daria sqrt(0.02)<0.2. Resultado (1.9,1.8), evidenciando ordem x antes de y.
- **Automação:** 17 casos novos de movimento livre, bloqueios, deslizamento repetido, ordem no canto, limites e entradas inválidas. 384 testes aprovados; Ruff, formatação e diff aprovados.
- **Validação do desenvolvedor:** confirmou “Pode seguir, validei.” após receber procedimento sem janela; sem saídas individuais relatadas.
- **Limites:** ainda sem integração ao loop ou proteção para deslocamentos grandes; M3-6 seguirá na mesma branch.


## 26. M3-6 — Tempo limitado, subdivisão e integração

- **Branch:** `feat/m3-4-5-6-add-player-collision`, após `b49c4b3` de M3-5.
- **Contas prévias:** 0.5 s medidos aceitam apenas 0.1 s, descartando 0.4 s. A 1 unidade/s, deslocamento reto aceito 0.1 unidade. Para 0.35 unidade, ceil(0.35/0.1)=4 passos de 0.0875; com raio 0.04, ceil(0.35/0.04)=9 passos menores que 0.04.
- **Parede intermediária:** início x=1.5, velocidade 50, tempo aceito 0.1: destino livre x=6.5, além da parede x=[3,4]. Subdividir impede saltá-la; raio 0.2 exige centro antes de x=2.8, conservando o último passo livre.
- **Automação:** 13 novos casos de tempo limitado para avanço/giro, passos grandes com parede intermediária, diagonal com deslizamento, entradas inválidas, limite de cada subpasso e início ocupado. Integração com display dummy confere bloqueio antes do desenho e validação do volume antes de abrir a janela. 397 testes totais aprovados; Ruff, formatação e diff aprovados.
- **Procedimento visual fornecido:** manter W até parede, deslizar com W+A/W+D, tentar canto, recuar/girar e repetir com A/D, conferir Escape e fechamento.
- **Conferência do desenvolvedor:** respondeu “Ficou muito legal! Pode concluir” após receber o procedimento. Confirmação registrada sem atribuir resultados individuais não relatados; a IA não observou diretamente a janela.
- **Estado:** M3-4/M3-5/M3-6 concluídas neste grupo; integração por PR separada. M3-7 permanece pendente para consolidação de cantos, aproximações oblíquas, movimentos grandes e navegação.
- **Limites:** ordem x/y e rejeição integral do passo bloqueado podem deixar folga; movimento com giro simultâneo depende da subdivisão temporal; excesso de tempo é descartado. Não há detecção contínua ou carregador de mapas.


## 27. M3-7 — Validação consolidada de navegação e colisões

- **Branch:** `test/m3-7-validate-navigation-and-collision`, criada da main `5b09554`, sincronizada com origin e contendo M3-4/M3-5/M3-6 pelo PR #13.
- **Escopo:** 21 casos adicionais em `tests/test_navigation.py`, sem alteração dos algoritmos. Quatro aproximações oblíquas, quatro aproximações repetidas aos cantos, oito movimentos grandes contra paredes/limites, quatro comparações temporais e um percurso ao redor de obstáculo.

### Contas independentes e ajuste do exemplo

Direção (0.8,0.6) tem comprimento 1 pelo triângulo 3-4-5. Em 0.05 s a 1 unidade/s, solicita (0.04,0.03). Começar em x=3.79, raio 0.2, faz x=3.83 sobrepor a parede que começa em x=4; x permanece 3.79 e y avança 0.03. Sinais e posição são espelhados para cobrir quatro quadrantes.

O primeiro exemplo usava 0.1 s e x=3.75, esperando rejeição integral de x. A execução revelou uma expectativa incompleta: arredondamento colocou o comprimento ligeiramente acima de 0.1, gerando dois subpassos; o primeiro avanço de 0.04 em x ainda cabia. O exemplo foi movido para longe dessa fronteira numérica, sem alterar o algoritmo ou ocultar a dependência do resultado da subdivisão junto à parede.

Nos cantos do obstáculo [3,4] × [3,4], conferir a distância ao canto conhecido maior que 0.2 e coordenadas ainda no quadrante externo dispensa usar `can_occupy` como oráculo. Movimentos grandes devem parar antes das faces menos o raio: centros entre 1.2 e 3.8 na sala fechada ou entre 0.2 e 4.8 na grade aberta. A folga final é limitada ao tamanho de um passo, com tolerância numérica.

Em espaço livre, 10 atualizações de 0.1 s, 20 de 0.05 s e 40 de 0.025 s totalizam 1 s: avanço de uma unidade, lateral de uma unidade, diagonal com componentes 1/sqrt(2), ou giro isolado de pi/2. Não se exige equivalência com giro e translação simultâneos ou após descarte de tempo.

O percurso contorna por cima o obstáculo: de (2.5,3.5), norte 1 até (2.5,2.5), leste 2 até (4.5,2.5), sul 1 até (4.5,3.5), retornando pelo mesmo caminho. Coordenadas esperadas em cada trecho e distâncias ao retângulo são verificadas sem duplicar raycasting ou o resolvedor.

### Automação, conferência manual e conclusão

- **Automação:** 418 testes aprovados; Ruff, formatação e `git diff --check` aprovados. Testes de navegação executam sem abrir janela.
- **Procedimento fornecido:** abrir sequencialmente sala, corredor e mundo 7 × 7 com borda sólida e obstáculo na célula (3,3), usando o mesmo executor. Tentar diagonais contra paredes/cantos, percorrer corredor nos dois sentidos, contornar obstáculo, soltar teclas e conferir encerramento.
- **Confirmação do desenvolvedor:** respondeu “Tudo funcional, pode prosseguir” após receber as três cenas. A IA não observou diretamente a janela; não são atribuídos resultados individuais adicionais.
- **Conclusão:** M3-7 e M3 concluídos no ambiente atual. Critérios revisados: comandos e giro, equivalência temporal em espaço livre dentro do limite, volume fora de paredes, deslizamento, obstáculos e limites bloqueados nos casos testados. Limitações da aproximação discreta permanecem documentadas; não se afirma detecção contínua. Integração por PR e eventual tag são separadas. M4 não iniciado.


## 28. M4-1/M4-3/M4-4 — Análise de texto e validação

- **Branch:** `feat/m4-1-2-3-4-add-map-loader`, baseada em `1887add`, com M3-7 integrado pelo PR #14. Árvore inicialmente limpa.
- **Autorização especial desta sessão:** o desenvolvedor autorizou implementação e commits locais de M4 sem aguardar validação de cada etapa, com roteiro de conferência posterior e sem alterar o remoto. Isso não constitui aprovação manual do resultado.
- **Contas independentes:** sala 5 × 5 tem nove células livres. Ângulos 90/450 graus dão pi/2 e -90 dá 3*pi/2. Centro x=1.3 tem distância 0.3 da parede que termina em x=1: raio 0.2 cabe, raio 0.3 toca e é rejeitado.
- **Automação:** 47 novos casos de estrutura, linhas de erro, LF/CRLF, quebra final opcional, conversão angular, domínio numérico, volume inicial e imutabilidade. 465 testes totais aprovados; conferência manual pendente.
- **Decisões de sintaxe:** um ou mais espaços ASCII entre campos PLAYER, sem espaços externos; números decimais com sinal e expoente, sem separadores ou valores não finitos. Grade não é corrigida. Regras registradas na especificação sem duplicar a implementação.

- **Verificação estática desta entrega:** Ruff apontou ordenação dos imports; após corrigir, Ruff, formatação e `git diff --check` passaram.


## 29. M4-2/M4-4 — Leitura UTF-8 separada da análise

- **Branch:** `feat/m4-1-2-3-4-add-map-loader`.
- **Automação:** dez casos novos usando diretórios temporários verificam LF/CRLF, caminho com espaços, releitura após edição, arquivo ausente, diretório no lugar de arquivo, erro de permissão simulado, UTF-8 inválido com linha, origem de erro sintático e encaminhamento do raio. Um processo Python separado comprova análise sem importar Pygame. 475 casos totais aprovados.
- **Resultado esperado da edição:** mudar a célula (1,1) da sala de livre para sólida não afeta o início (2.5,2.5); a primeira carga preserva 0 e a segunda retorna 1. Nenhum cache ou alteração retroativa é aceitável.
- **Limites:** permissão negada é simulada para resultado independente do usuário do sistema; o teste de leitura não substitui a conferência visual. M4 segue aguardando integração de execução e conferência manual posterior.

- **Verificações estáticas:** Ruff, formatação e `git diff --check` aprovados nesta entrega.


## 30. M4-5/M4-6 — Mapas externos na linha de comando

- **Branch:** `feat/m4-5-6-load-maps-from-command-line`, criada sobre o carregador em `28714a0`, sem merge ou modificação da main. A branch anterior é `feat/m4-1-2-3-4-add-map-loader`; ambas são locais e formam uma sequência para revisão.
- **Decisões:** caminho obrigatório, sem busca implícita de arquivos do repositório no pacote; `--help` não abre janela. Mesma configuração usada para carregar e mover. `MapLoadError` mostra caminho/linha e sai com código 2; problemas inesperados não são ocultados.
- **Geometria independente:** sala 5 × 5, início (2.5,2.5), face leste x=4, profundidade 1.5. Corredor externo 8 × 5, início (1.5,1.5), face leste x=7, profundidade 5.5. Não confundir com o corredor de estudo de M2.
- **Percurso automatizado do corredor:** topo (1.5,1.5) até (6.5,1.5), sul até (6.5,3.5), oeste até (5.5,3.5), volta pelo topo e explora (1.5,3.5) até (3.5,3.5). A 1 unidade/s, dez atualizações de 0.1 s percorrem uma unidade; todos os pontos ficam no centro das passagens.
- **Edição do mapa:** cópia temporária da sala recebe parede na célula (3,2). A face passa de x=4 para x=3 e a profundidade do raio leste muda de 1.5 para 0.5 após nova carga, sem alterar o mundo anterior.
- **Automação:** 15 casos novos entre seleção/diagnóstico, integração de cada mapa ao desenho real com display dummy, fechamento por evento real, origem e raio compartilhados, funcionamento fora do diretório do projeto, profundidades e percurso. 490 testes totais aprovados. Ruff, formatação e `git diff --check` aprovados.
- **Limites:** display dummy e percursos programados não substituem a conferência visual/teclado. Roteiro em [conferencia_m4.md](conferencia_m4.md), sem exigir edição dos mapas originais. M4 não declarado concluído; aprovação do código, execução manual e aprendizado permanecem pendentes.


## 31. M4 — Aprovação e integração

- **Confirmações do desenvolvedor:** “Está tudo aprovado”, seguida de “Pronto. PR feitos, e tudo atualizado”. Registram aprovação do código e da conferência manual de M4, sem inventar resultados individuais do roteiro.
- **Integração observada localmente:** PR #15 em `550f814` (carregador), PR #16 em `8930134` (linha de comando); main e referência local origin/main em `8930134`, também apontado pela tag `M4`. Nenhum push, merge ou tag realizado pela IA para este registro.
- **Automação da implementação:** 490 testes aprovados, Ruff, formatação e diff aprovados conforme seções anteriores. Não foram executados novamente testes de comportamento nesta atualização apenas documental.
- **Conferência do registro:** revisão das referências Git, estados e diff documental. A edição local do desenvolvedor em `maps/room.map` foi preservada fora desta alteração; não se atribui a ela o resultado anterior da suíte.
- **Conclusão:** M4-1 a M4-6 e M4 concluídos no ambiente atual. O relato de aprendizagem em palavras próprias permanece separado e não foi inventado. M5 ainda não iniciado.


## 32. M5-1 e M5-2 — API pública e controle da sessão

- **Branch.** `feat/m5-1-2-expose-session-api`, baseada na `main` em `f626cf8`. O desenvolvedor revisou e integrou a API à `main` em `85bc805`. [PR #18](https://github.com/MatheusPiassiC/retro_fps_engine/pull/18)
- **Avanço sem Pygame.** Um processo Python isolado, fora do repositório, carrega `room.map` pela API pública e avança por 0,1 s. A 1 unidade/s para leste, o x deve passar de 2,5 para aproximadamente 2,6. O y e o ângulo se mantêm e o estado inicial do mapa segue disponível. O teste verifica que Pygame não foi importado.
- **Desenho a partir do estado.** O centro de uma superfície 21 × 21 representa a direção frontal. Da posição inicial da sala, a face leste em x = 4 aparece no centro. Girar por 0,1 s a `5*pi` rad/s dá `pi/2` radianos e mostra a face sul em y = 4, com a cor correspondente. A superfície funciona com o display fechado.
- **Erros e regressões.** A posição x = 3,75 tem 0,25 unidade de folga até a parede leste. O raio padrão de 0,2 cabe e raio de 0,25 toca a parede, portanto é rejeitado. Campo de visão zero falha na construção. Tempo negativo falha sem substituir o estado atual. Os testes de `run()` continuam cobrindo fundo sólido, cena estática, movimento, visão, colisões, escala e saída.
- **Resultado.** 495 testes aprovados. Ruff, formatação e `git diff --check` aprovados. A conferência visual da demonstração está prevista em M5-5.


## 33. M5-3 e M5-4 — Aplicação externa de exploração

- **Branch.** `feat/m5-3-4-add-external-exploration-demo`, atualizada sobre a `main` em `85bc805` após a integração da API. O desenvolvedor integrou a demonstração à `main` em `4f45b2c`. [PR #19](https://github.com/MatheusPiassiC/retro_fps_engine/pull/19)
- **Composição.** Em outro diretório, caminhos absolutos da sala e do corredor carregam os inícios `(2.5, 2.5)` e `(1.5, 1.5)` definidos nos arquivos. O perfil padrão fornece 640 × 480 e 320 × 200 ao executor. `large` fornece 800 × 600 e 400 × 250. O teste confere também que o mesmo objeto `MovementConfig` chega ao carregador e ao executor.
- **Falhas antes da janela.** Um processo isolado fora do projeto usa o pacote instalado. `--help` apresenta os controles e sai com código 0. Argumento ausente, perfil inválido e grade irregular saem com código 2. A grade irregular tem uma segunda linha curta na linha 3 do arquivo, que deve aparecer no diagnóstico. Esses casos terminam sem importar Pygame.
- **Resultado.** 501 testes aprovados. Ruff, formatação e `git diff --check` aprovados. O teste de composição observa os argumentos do executor. A etapa M5-5 executa o desenho e o encerramento nas quatro combinações.


## 34. M5-5 — Dois mapas nos dois perfis

- **Branch.** `test/m5-5-validate-exploration-configurations`, atualizada sobre a `main` em `4f45b2c` após o merge da demonstração.
- **Geometria esperada.** A sala começa em `(2.5, 2.5)` a 1,5 unidade da face leste em x = 4. O corredor começa em `(1.5, 1.5)` a 5,5 unidades da face leste em x = 7. Ambos olham para leste. O centro do quadro deve ter a cor de face em x.
- **Escala esperada.** Nos dois perfis a imagem dobra de tamanho. `default` produz 640 × 400 em uma janela de 640 × 480, com faixas de 40 pixels acima e abaixo. `large` produz 800 × 500 em uma janela de 800 × 600, com faixas de 50 pixels. O teste verifica os pixels nas transições entre as faixas, o teto e o piso.
- **Execução.** Os quatro casos abrem a aplicação com caminhos absolutos a partir de um diretório temporário, desenham com o driver `dummy` e apresentam um quadro. Um evento `QUIT` em `default` ou `KEYDOWN` com Escape em `large` encerra a sessão e libera o display.
- **Conferência complementar.** Um processo Python isolado executou as mesmas quatro combinações no driver `offscreen`. Os quadros capturados mostraram a parede frontal próxima na sala e a passagem mais profunda no corredor. Em cada execução, 60 passos de avanço de 0,1 s pediram um percurso de 6 unidades a 1 unidade/s. Com raio de 0,2, o centro deve parar antes de x = 3,8 na sala e x = 6,8 no corredor. As posições observadas ficaram abaixo desses limites e o último comando de avanço manteve a posição.
- **Revisão.** O exemplo importa a API e o executor do pacote. O raycasting, a projeção e as colisões são chamados pela sessão da engine. A validação usa os arquivos dos dois cenários e configurações passadas como argumentos.
- **Conferência visual.** O desenvolvedor respondeu “As quatro combinações estão aprovadas” à conferência de teclado e janela. O [roteiro](../examples/exploration/README.md#conferência-de-m5-5) reúne os comandos e os resultados esperados.
- **Resultado.** 505 testes aprovados. Ruff, formatação e `git diff --check` aprovados sobre a base integrada. Os critérios de M5 foram verificados pela API pública, pela execução da demonstração e pela conferência visual aprovada pelo desenvolvedor.
- **Integração.** O desenvolvedor integrou a validação e o fechamento do M5 à `main` em `0efe6a5`. [PR #20](https://github.com/MatheusPiassiC/retro_fps_engine/pull/20)


## 35. M6-1 e M6-2 — Impacto e desenho da textura

- **Branch.** `feat/m6-1-2-render-wall-textures`, criada sobre `cb2a53f` após a integração do roadmap.
- **Coluna esperada.** De `(2.25, 2.25)`, os raios cardeais encontram as faces em `x = 4`, `x = 1`, `y = 4` e `y = 1`. Todos chegam a um quarto de unidade da extremidade de menor coordenada. Em quatro colunas, isso seleciona o índice 1 para leste e norte. Na ordem invertida `[3, 2, 1, 0]`, a segunda coluna tem índice 2 para oeste e sul. O raio oblíquo que sai de `(2.5, 1.5)` com direção `(2, 1)` cruza `x = 4` quando o parâmetro vale `0.75` e também chega a `y = 2.25`.
- **Cantos.** O ponto `(1, 1)` está no fim da face vertical da célula `(1, 0)`, na última coluna. Se essa célula estiver livre e o raio entrar por `y` na diagonal `(1, 1)`, o mesmo ponto é o início da face horizontal. Como a leitura para sul é invertida, o teste também espera a última coluna.
- **Linhas esperadas.** Na sala, a partir de `(3.875, 2.25)` mirando leste, a parede em `x = 4` está a `1/8` de unidade. Para largura interna 1 e visão de 60°, a altura projetada é `4 × √3 ≈ 6,93` pixels. O teste usa oito linhas com cores distintas. Na tela de 10 linhas, espera as oito cores entre uma linha de teto e uma de piso. Na tela de quatro linhas, os centros ficam a `−1,5`, `−0,5`, `0,5` e `1,5` pixel do meio. Cada deslocamento corresponde a cerca de `8 / 6,93` linhas de textura por pixel. Partindo da metade da imagem, os índices são 2, 3, 4 e 5. Para profundidade zero, a altura projetada supera 800 mil pixels e os quatro pixels leem as linhas 3, 3, 4 e 4.
- **Integração.** `Session.draw()` troca da segunda para a terceira coluna após girar 90° de leste para sul. Com o driver `dummy`, `run()` apresenta a cor de uma textura de um pixel e encerra com um evento de saída. O tipo inválido e as dimensões nulas são rejeitados antes do display. A suíte cobre as cores sólidas e o uso da API de geometria sem carregar Pygame.
- **Exemplo executado.** Com o driver `dummy`, o roteiro abaixo apresentou um quadro de cada mapa. Na face leste do centro da tela, os pixels amostrados cobriram as quatro faixas em ordem crescente de vermelho. Um evento de saída encerrou cada execução.
- **Sondagem de desenho.** No início da sala, com imagem interna de 320 × 200 e textura de 64 × 64, limitar o índice uma vez por faixa reduziu a mediana de cerca de 38 ms para 26 ms por chamada a `Session.draw()`. Foram medidas dez chamadas por série. M6-4 fará a comparação com e sem textura durante a navegação nos dois mapas.
- **Resultado.** 525 testes aprovados. `python -m ruff check .`, `python -m ruff format --check .` e `git diff --check` aprovados.
- **Integração.** O desenvolvedor integrou a entrega à `main` em `a105a41`. [PR #22](https://github.com/MatheusPiassiC/retro_fps_engine/pull/22)

### Conferência visual com faixas

Na raiz do repositório, com a `.venv` ativa, execute o exemplo. Ele cria a mesma textura de faixas dos testes e abre o mapa pela API móvel.

```sh
python - maps/room.map <<'PY'
import sys

import pygame

from retro_fps import load_map
from retro_fps.engine import run

texture = pygame.Surface((4, 8))
for column, red in enumerate((30, 90, 170, 235)):
    for row, green in enumerate((20, 45, 60, 105, 140, 180, 212, 246)):
        texture.set_at((column, row), (red, green, 80))

scene = load_map(sys.argv[1])
run(world=scene.world, player=scene.player, wall_texture=texture)
PY
```

1. Olhe de frente para as paredes da sala. Em cada face de célula, as quatro faixas verticais vão da menor à maior intensidade de vermelho, da esquerda para a direita. Elas acompanham a parede quando você gira com as setas ou se desloca com `A` e `D`.
2. Na posição inicial, as oito faixas horizontais cabem na parede à frente. Avance com `W` até a colisão. O topo e a base saem da tela e a imagem passa a mostrar as faixas do meio. Recue com `S` para ver as faixas das extremidades voltarem.
3. Feche a janela com `Escape`. Troque `maps/room.map` por `maps/corridor.map` na primeira linha e repita a conferência ao percorrer o corredor.


## 36. M6-3 — Seleção de imagem na demonstração

- **Branch.** `feat/m6-3-select-exploration-wall-texture`, criada sobre `a105a41`.
- **Imagem esperada.** O PNG de 64 × 64 tem quatro faixas verticais e oito horizontais. No centro da janela, o pixel amostrado fica logo à direita e abaixo do meio da imagem interna. No corredor a 320 × 200, seu raio parte de `(1.5, 1.5)` e alcança `x = 7` em `y ≈ 1.51`. Como a leitura da face leste cresce em `y`, o meio da célula é ultrapassado por pouco e a amostra cai na terceira faixa vertical, com vermelho 170. Logo abaixo da metade da altura, cai na quinta faixa horizontal, com verde 140. O azul é 80 em toda a imagem. Com a opção omitida, a amostra é a cor sólida da face leste.
- **Execução.** `room.map` e `corridor.map` foram executados nos dois perfis com e sem imagem, totalizando oito casos com o driver `dummy`. Os casos com imagem usam um caminho relativo com espaços a partir de outro diretório. Os testes conferem a cor no quadro apresentado, a ampliação e as faixas pretas, além da saída por evento ou Escape.
- **Falhas.** Um arquivo ausente e um PNG inválido geram o caminho da imagem e código 2 antes da janela. A ajuda lista `--texture`. Um mapa inválido com a opção de textura termina com o erro do mapa antes de importar Pygame.
- **Resultado.** 533 testes aprovados, além de Ruff, formatação e `git diff --check`. Os comandos usam a imagem original incluída no repositório. [Demonstração com textura](../examples/exploration/README.md#textura-de-parede--m6-3)
- **Integração.** O desenvolvedor confirmou que a demonstração funcionou e integrou a entrega à `main` em `d2d56bd`. [PR #23](https://github.com/MatheusPiassiC/retro_fps_engine/pull/23)


## 37. M6-4 — Navegação texturizada e desempenho

- **Branch.** `test/m6-4-validate-textured-exploration`, criada sobre `b8723d0` após a integração do roadmap de M7.
- **Colisão esperada.** Da posição inicial, seis segundos a 1 unidade/s pedem seis unidades de avanço para leste. As faces ficam em `x = 4` e `x = 7`. Com raio 0,2, o centro deve parar antes de `x = 3.8` na sala e `x = 6.8` no corredor, a até um passo de `1/30` de unidade desses limites. Um passo adicional no mesmo sentido mantém a posição.
- **Recorte esperado.** Em 320 × 200 com campo de visão de 60°, a altura é aproximadamente `277,1 / profundidade`. Nas posições iniciais, as paredes a 1,5 e 5,5 unidades projetam cerca de 185 e 50 pixels, com espaço para teto e piso. Ao parar junto à parede, a profundidade fica entre cerca de 0,2 e 0,234 e a projeção passa de 1100 pixels. No centro horizontal, a primeira e a última linha da tela ficam nas duas faixas do meio da textura, com verde 105 e 140.
- **Giro e deslocamento.** Um segundo de giro à direita leva a câmera de leste a sul. O raio central da nova vista toca a parede a mais de três quartos da célula em `x`. A leitura em `x` decrescente seleciona a primeira faixa vermelha, de valor 30. Avançar por um segundo aumenta `y` em uma unidade. Deslocar-se para a direita por meio segundo reduz `x` em 0,5 unidade e leva a amostra à terceira faixa, de vermelho 170.
- **Encerramento.** A suíte repete os casos da demonstração com os dois mapas, os dois perfis e os dois modos de parede. O driver `dummy` verifica a saída por evento de janela e por Escape.

### Medição em 320 × 200

O script `examples/exploration/benchmark.py` carrega os mapas e a textura de faixas de 64 × 64 antes de medir. Em cada execução, uma sessão começa na posição do mapa e aquece com 30 quadros parados. O percurso usa passos de `1/30` de segundo. São 6 s de avanço, 1 s de giro à direita, 1 s de avanço e 0,5 s de deslocamento lateral para a direita. Cada modo repete o percurso três vezes por mapa, alternando a ordem dos modos entre as repetições. Isso dá 765 quadros medidos por caso.

O relógio mede `Session.update()` e `Session.draw()` em uma superfície interna de 320 × 200. A medição ocorre sem janela, ampliação de imagem ou espera do limitador. O P95 indica o tempo dentro do qual 95% dos quadros foram processados. A estimativa de FPS divide 1000 pela média em milissegundos. A referência de 30 FPS corresponde a 33,3 ms por quadro.

Ambiente da medição de 30 de novembro de 2026. Pop!_OS 24.04 LTS em x86-64, Intel Core i5-12450H, Python 3.12.3 e Pygame 2.6.1.

| Mapa | Paredes | Quadros | Média (ms) | P95 (ms) | FPS estimados |
|---|---|---:|---:|---:|---:|
| `room.map` | Sólidas | 765 | 1,36 | 1,54 | 733,6 |
| `room.map` | Texturizadas | 765 | 14,35 | 25,91 | 69,7 |
| `corridor.map` | Sólidas | 765 | 1,59 | 1,99 | 629,3 |
| `corridor.map` | Texturizadas | 765 | 21,64 | 27,55 | 46,2 |

Com textura, a média e o P95 ficaram abaixo de 33,3 ms nos dois mapas. Os valores registram o custo da sessão neste ambiente e servem de referência para comparar a projeção de piso e teto em M7.

### Resultado e conferência visual

535 testes aprovados. Ruff, formatação e `git diff --check` aprovados. Os comandos para conferir na janela o giro, o recorte, as colisões e a saída estão no README da demonstração. [Roteiro de M6-4](../examples/exploration/README.md#conferência-de-m6-4)

O desenvolvedor confirmou a conferência visual de M6-4 e integrou a entrega à `main` em `526a7b6`. A aprovação e a medição nos dois mapas encerram M6. [PR #25](https://github.com/MatheusPiassiC/retro_fps_engine/pull/25)


## 38. M7-1 e M7-2 — Materiais de parede

- **Branch.** `feat/m7-1-2-render-wall-materials`, criada sobre `3baf29e` após o fechamento de M6.
- **Face esperada.** Uma célula de parede em `(1, 1)` ocupa o quadrado entre 1 e 2 nos dois eixos. Os quatro raios cardeais, cada um a meia unidade da fronteira que atravessa, atingem respectivamente a face oeste, leste, norte ou sul conforme sua origem. No corredor, o raio de `(2.5, 1.5)` para sul atravessa `y = 2` e recebe a imagem da face norte de `(2, 2)`. O raio de `(1.5, 2.5)` para leste atravessa `x = 2` na face oeste da mesma célula e recebe a imagem da célula. Da posição inicial, o raio para leste atinge `(7, 1)`. Sem associação para essa parede no teste, usa a imagem geral quando fornecida e a cor sólida por eixo quando omitida.
- **Recorte.** O caso a `1/8` de unidade da parede da sala continua mostrando as linhas 2 a 5 numa tela de quatro linhas ao usar a textura de 4 × 8 da face com uma imagem geral de 1 × 1. O resultado verifica que as dimensões usadas na projeção da textura são as da imagem selecionada.
- **Duas imagens no mesmo quadro.** Na vista inicial do corredor em 320 × 200, a coluna 160 chega a `(7, 1)` em `y ≈ 1.51` e mostra as faixas. A coluna 300 avança cerca de 0,507 em `y` por unidade em `x`. Cruza `y = 2` em `x ≈ 2.49`, na face norte de `(2, 2)`. Na leitura invertida dessa face, o impacto cai na coluna 32 do quadriculado de 64 × 64. A linha de tela 100 fica logo abaixo do centro e lê a linha 32 da textura. O driver `dummy` confirma os pixels RGB `(170, 140, 80)` das faixas e `(18, 90, 150)` do quadriculado no quadro apresentado pela demonstração, seguido pelo encerramento da janela.
- **Dados e compatibilidade.** Os testes conferem a cópia das associações, a validação antes do display, o caminho relativo ao TOML e o reaproveitamento da imagem referida por dois nomes e por `--texture`. TOML ausente ou inválido, imagem ausente, referência desconhecida e atribuição inválida ou repetida geram diagnóstico com código 2. A ajuda e os erros de mapa seguem testados sem importar Pygame, e os casos de M6 cobrem as cores sólidas e a textura geral.
- **Revisão de caminhos.** A demonstração resolve e valida o destino do TOML e das imagens que ele indica antes da leitura. Em uma execução a partir de `cena/`, os arquivos em `cena-vizinha/` estão fora dos diretórios permitidos, mesmo quando o caminho é absoluto ou usa um link na pasta de execução. Seis testes verificam código 2 e confirmam que a CLI não abre esses arquivos. [Alerta do SonarCloud](https://sonarcloud.io/project/issues?id=MatheusPiassiC_retro_fps_engine&issues=AaIuHt3eBaGTKaiDKSMk&open=AaIuHt3eBaGTKaiDKSMk&pullRequest=27)
- **Conferência visual.** O desenvolvedor aprovou o roteiro do corredor no PR #27. O teste do quadro com duas texturas continua cobrindo o TOML de exemplo na revisão de caminhos. [Comando e roteiro visual](../examples/exploration/README.md#materiais-de-parede--m7-1-e-m7-2)
- **Resultado.** 573 testes aprovados, além de Ruff, formatação e `git diff --check`.
- **Integração.** Após a aprovação visual e a correção de caminhos, o desenvolvedor integrou a entrega à `main` em `b939db3`. [PR #27](https://github.com/MatheusPiassiC/retro_fps_engine/pull/27)


## 39. M7-3 — Projeção e materiais do piso

- **Branch.** `feat/m7-3-render-floor-textures`, criada sobre `b939db3`.
- **Profundidade esperada.** Com escala 160, meia unidade de altura a profundidade 1 ocupa 80 pixels. Para ocupar 40 pixels abaixo do horizonte, a distância dobra para 2 unidades. Para ocupar 20, sobe para 4. O centro da linha 100 numa imagem de altura 201 coincide com o horizonte. Numa imagem de altura 200, ele fica a meio pixel do horizonte.
- **Amostra esperada.** Uma imagem interna de 9 × 5 e um campo de visão de 90° dão escala 4,5. A linha de índice 4 fica dois pixels abaixo do horizonte e tem profundidade 1,125. Na coluna central, olhar para leste a partir de `(1.125, 3.5)` ou para sul a partir de `(2.25, 2.375)` leva ao mesmo ponto `(2.25, 3.5)`. A célula `(2, 3)` tem imagem de 4 × 4 com uma cor conhecida na coluna 1 e na linha 2. O teste confere essa cor nas duas posições e a troca de célula na linha de índice 3. Outros casos conferem o fundo no horizonte e fora da grade.
- **Cobertura pela parede.** Numa imagem de 9 × 9 com a mesma escala, a parede em `x = 2` a partir de `x = 0.875` ocupa as linhas de índice 2 a 6. Na linha 5, o ponto do piso ficaria em `x = 3.125`, atrás da parede, e o pixel mantém a cor de parede. Na linha 8, o ponto fica em `x = 1.4375`, na frente, e recebe a textura.
- **Demonstração.** Na coluna 160 do quadro inicial do corredor em 320 × 200, a linha 199 encontra piso em `x ≈ 2.89` e a linha 180 em `x ≈ 3.22`, ambas na linha 1 do mapa. Os testes conferem o quadriculado em `(2, 1)` e as faixas em `(3, 1)` no mesmo quadro que as paredes texturizadas. O teste da CLI também cobre célula sólida, campo de face inválido para piso e atribuição repetida.
- **Resultado.** 587 testes aprovados, além de Ruff, formatação e `git diff --check`. [Roteiro visual do piso](../examples/exploration/README.md#piso-por-célula--m7-3)
- **Integração.** O desenvolvedor integrou M7-3 à `main` em `3b6d542`. [PR #28](https://github.com/MatheusPiassiC/retro_fps_engine/pull/28)


## 40. M7-4 e M7-5 — Teto e validação dos materiais

- **Branch.** `feat/m7-4-5-render-ceilings-and-validate-materials`, criada sobre `3b6d542`. A entrega reúne o teto, a conferência de M7 e o README da disciplina.
- **Profundidade e amostra esperadas.** Com escala 160 e altura 201, os centros das linhas 60 e 140 ficam a 40 pixels do horizonte. A meia unidade entre a câmera e cada plano dá profundidade `80 / 40 = 2`. No quadro de 9 × 5 usado no teste de desenho, a escala é 4,5 e o par de linhas 0 e 4 dá profundidade `2.25 / 2 = 1.125`. Olhando para leste de `(1.125, 3.5)`, o raio central encontra `(2.25, 3.5)` nos dois planos. O teto de 8 × 6 usa a coluna `0.25 × 8 = 2` e a linha `0.5 × 6 = 3`. O teste confere essa cor com e sem imagem no piso, o fundo no horizonte e fora da grade e a amostra RGB opaca.
- **Cobertura pela parede.** No caso de 9 × 9, a parede em `x = 2` está a 1,125 unidade e projeta quatro pixels em torno do centro. Os raios das linhas 3 e 5 apontariam para `x = 3.125`, atrás da parede. O teste confirma que a cor de parede prevalece. Nas linhas 0 e 8, os raios encontram `x = 1.4375`, à frente da parede, e as cores dos planos ficam visíveis.
- **Movimento na sala.** Na posição de teste `(1.25, 2.25)`, o par de linhas 0 e 4 lê `(2.375, 2.25)`. Avançar por meio segundo muda a amostra para `(2.875, 2.25)`. As imagens de 8 × 8 passam da coluna 3 à coluna 7 na mesma célula. Girar 90° à direita leva a amostra a `(1.75, 3.375)`, onde o piso é sólido e o teto tem outro material. O teste confere as cores antes e depois de cada comando.
- **Quadro do corredor.** O teste da demonstração confere seis pixels do mesmo quadro. As duas paredes mantêm as amostras de M7-2. Na coluna interna 160, as linhas 0 e 199 encontram a célula `(2, 1)`, com faixas no teto e quadriculado no piso. O par 19 e 180 encontra `(3, 1)`, com quadriculado no teto e faixas no piso. O teste também verifica o encerramento da janela no driver `dummy`.
- **Instalação e execução.** Uma nova `.venv` temporária com Python 3.12.3 recebeu a instalação editável com `python -m pip install -c requirements-dev.txt -e '.[dev]'`. `python -m pip check` aprovou as dependências. Com o driver `dummy`, foram conferidos os comandos do visor para a sala e o corredor, a demonstração com TOML, o perfil `large` e a escolha da imagem de parede. Cada execução apresentou um quadro nas dimensões esperadas e encerrou por evento de janela. O trecho de API do README atualizou a posição para aproximadamente `(2.6, 2.5)` e desenhou em 320 × 200.

### Medição dos materiais em 320 × 200

`python examples/exploration/benchmark.py` reaproveita o percurso, o aquecimento e o passo de M6-4. A ordem dos três modos gira a cada repetição. São 765 quadros medidos para cada combinação de mapa e modo. O modo com as três superfícies usa faixas nas paredes e no piso e quadriculado no teto em todas as células livres, com imagens de 64 × 64.

A medição de 1 de dezembro de 2026 usou Pop!_OS 24.04 LTS em x86-64, Intel Core i5-12450H, Python 3.12.3 e Pygame 2.6.1. O tempo inclui atualização e desenho na superfície interna. A ampliação, a apresentação em janela e a espera do limitador ficam fora da medida. [Procedimento de M6-4](#medição-em-320--200)

| Mapa | Modo | Quadros | Média (ms) | P95 (ms) | FPS estimados |
|---|---|---:|---:|---:|---:|
| `room.map` | Sólido | 765 | 1,30 | 1,48 | 768,8 |
| `room.map` | Paredes texturizadas | 765 | 13,01 | 23,58 | 76,9 |
| `room.map` | Paredes, piso e teto texturizados | 765 | 14,48 | 24,91 | 69,1 |
| `corridor.map` | Sólido | 765 | 1,47 | 1,66 | 679,6 |
| `corridor.map` | Paredes texturizadas | 765 | 21,56 | 27,18 | 46,4 |
| `corridor.map` | Paredes, piso e teto texturizados | 765 | 31,49 | 45,65 | 31,8 |

Com as três superfícies texturizadas, a média ficou abaixo da referência de 33,3 ms nos dois mapas. O P95 do corredor atingiu 45,65 ms. Ao acrescentar os planos, o custo médio subiu cerca de 1,5 ms na sala e 9,9 ms no corredor.

### Resultado e conferência visual

596 testes aprovados, além de Ruff, formatação e `git diff --check`. O roteiro cobre as transições, a oclusão pelas paredes, o movimento, as colisões e o modo de cores sólidas nos mapas atuais. [Roteiro de M7-5](../examples/exploration/README.md#conferência-de-m7-5)

A conferência visual e a análise do SonarCloud foram aprovadas. O merge integrou M7 à `main` em `20eabc9`. [PR #29](https://github.com/MatheusPiassiC/retro_fps_engine/pull/29)

## 41. M7-5 — Fortaleza de Basalto e perfil de apresentação

- **Circuito.** As 90 células livres do mapa são conectadas à entrada e têm materiais de piso e teto. O trajeto pelo centro mede 36 unidades, percorridas em 36 segundos a 1 unidade por segundo. Quatro giros de 90 graus acrescentam quatro segundos. O ensaio chegou ao ponto inicial `(2.5, 3.5)`.
- **Colisão.** A parede da grade começa em `y = 12`. Como o raio do jogador é 0,2, o centro precisa parar antes de `y = 11.8`. O avanço parou nesse limite por aproximação e um novo avanço manteve a posição. A passagem ao lado do salão foi atravessada durante o percurso.
- **Janela.** O teste com o driver `dummy` usa caminhos absolutos a partir de outro diretório. Confere o primeiro quadro de 1280 × 720, duas amostras do mesmo bloco ampliado da placa, o teto no topo e o tapete na base. Em X11, o ensaio apresentou 433 quadros durante o circuito com a parada na grade e encerrou com `Escape`. As capturas da entrada, do salão e da sala de serviço mostraram as transições previstas.
- **Verificações locais.** Passaram 597 testes, Ruff, a conferência de formatação e `git diff --check`.

### Medição do circuito

Em 7 de dezembro de 2026, a medição usou Pop!_OS 24.04 LTS em x86-64, Intel Core i5-12450H, Python 3.12.3 e Pygame 2.6.1. Cada uma das duas repetições aqueceu a cena por 30 quadros parados e percorreu o mesmo circuito em passos de 1/30 s. O cronômetro cobriu a atualização, o desenho em 256 × 144 e a ampliação com cópia em uma superfície de 1280 × 720 em memória.

| Quadros | Média (ms) | P95 (ms) | Referência de 30 FPS (ms) |
|---:|---:|---:|---:|
| 2400 | 22,06 | 29,54 | 33,33 |

O P95 ficou abaixo da referência na máquina medida. A conferência visual pelo desenvolvedor pode ser feita na tela que será usada ao vivo. [Comando e roteiro](../examples/exploration/README.md#fortaleza-de-basalto)
