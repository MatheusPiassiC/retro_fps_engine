# RetroFPS Engine

RetroFPS Engine é um projeto universitário sobre como construir uma engine 2.5D em Python e Pygame. A partir de uma grade bidimensional, o raycasting do projeto calcula o que aparece em cada coluna da tela e produz uma vista em primeira pessoa. Wolfenstein 3D é a referência conceitual. Os mapas e as texturas da demonstração foram criados para o projeto.

A entrega da disciplina reúne M0 a M7. É possível carregar mapas externos, explorar a sala e o corredor com colisões e aplicar materiais diferentes a células e faces de parede, piso e teto. A engine é um pacote que outras aplicações podem importar. [Missão](docs/missao.md) · [Roadmap](docs/roadmap.md)

## Preparação do ambiente

Use Python 3.12 ou superior. Abra um terminal na raiz do repositório e instale o pacote em um ambiente virtual.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
```

No Windows, crie o ambiente com `py -3.12 -m venv .venv` e ative com `.venv\Scripts\Activate.ps1` no PowerShell. Depois, use o mesmo comando de instalação. A instalação editável permite que as alterações no código do repositório sejam usadas na próxima execução.

Para instalar com as versões registradas no projeto, use `python -m pip install -c requirements-dev.txt -e '.[dev]'`. As dependências e os intervalos de versões são definidos no manifesto do pacote. [requirements-dev.txt](requirements-dev.txt) · [pyproject.toml](pyproject.toml) · [Pilha tecnológica](docs/pilha_tecnologica.md)

## Como executar

Com o ambiente ativo e uma sessão gráfica disponível, execute um cenário por vez na raiz do repositório.

### Visor do pacote com cores sólidas

```sh
python -m retro_fps maps/room.map
python -m retro_fps maps/corridor.map
```

A sala de 5 × 5 células permite observar a perspectiva e testar a colisão ao se aproximar de uma parede. O corredor de 8 × 5 tem um obstáculo interno e permite experimentar curvas e deslocamentos laterais.

### Demonstração com materiais de parede, piso e teto

```sh
python examples/exploration/main.py maps/corridor.map --materials maps/corridor.materials.toml
```

No quadro inicial, observe as faixas na parede ao fundo e a face quadriculada do obstáculo à direita. Na passagem, o piso começa quadriculado e o teto começa com faixas. Avance e gire para acompanhar a transição entre os materiais.

Use `--texture assets/textures/wall-stripes.png` para escolher uma imagem geral de parede, inclusive na sala. O perfil padrão desenha em 320 × 200 e amplia a imagem para 640 × 400, centralizada numa janela de 640 × 480. `--profile large` desenha em 400 × 250 numa janela de 800 × 600. `python examples/exploration/main.py --help` lista as opções. [Exemplos e roteiro de conferência](examples/exploration/README.md)

| Teclas | Ação |
|---|---|
| `W` / `S` | Avançar / recuar |
| `A` / `D` | Deslocar para a esquerda / direita |
| Setas esquerda / direita | Girar a visão |
| `Escape` | Fechar a janela |

O arquivo `.map` descreve a grade e a posição e orientação iniciais do jogador. Na demonstração, um TOML opcional associa nomes a imagens em `[textures]`. Entradas `[[walls]]` indicam uma parede e, opcionalmente, uma face. `[[floors]]` e `[[ceilings]]` indicam piso e teto de células livres. Nas paredes, a imagem da face tem prioridade sobre a da célula e a imagem geral escolhida em `--texture`. As superfícies sem imagem atribuída usam as cores sólidas da engine. [Formato de mapa](docs/formato_mapa.md) · [TOML de exemplo](maps/corridor.materials.toml)

## Arquitetura

A engine tem arquitetura modular em um único processo. A aplicação decide qual mapa e quais imagens carregar. A sessão recebe essas escolhas e coordena a geometria, o movimento e o desenho. O executor Pygame traduz o teclado em comandos e apresenta os quadros na janela.

```mermaid
flowchart LR
    A["Aplicação ou visor"] --> B["load_map: mundo e jogador"]
    B --> C["Session"]
    A -->|"materiais opcionais"| C
    D["run: teclado e relógio"] -->|"comando e tempo"| C
    C -->|"update"| E["Movimento e colisões"]
    C -->|"draw"| F["Câmera, raycasting e projeção"]
    F --> G["Superfície Pygame"]
    G --> D
```

- O mundo representa uma grade de células vazias e sólidas. O carregador valida o arquivo e o início do jogador. A geometria, o raycasting e as colisões funcionam sem inicializar Pygame.
- `Session.update` aplica o comando de movimento e o tempo. O jogador ocupa um círculo. O movimento em pequenos passos e a resolução por eixo permitem parar nas paredes e deslizar pelo eixo livre.
- `Session.draw` desenha na superfície escolhida pela aplicação. O raycasting usa DDA, um percurso que avança de fronteira em fronteira na grade até encontrar uma parede. A profundidade determina a altura desenhada. Piso e teto amostram a imagem da célula encontrada na direção do pixel.
- `retro_fps.engine.run` fornece o ciclo de janela, teclado, tempo e ampliação. A demonstração em `examples/` usa essa API para escolher cenário, perfil e materiais. [Contratos e decisões de arquitetura](docs/arquitetura.md)

### Uso como biblioteca

Uma aplicação também pode controlar o tempo e desenhar cada quadro. Execute este trecho com Python na raiz do repositório.

```python
import pygame

from retro_fps import MovementCommand, Session, load_map

scene = load_map("maps/room.map")
session = Session(scene.world, scene.player)
state = session.update(MovementCommand(forward=1), 0.1)
print(state.position)  # Aproximadamente (2.6, 2.5).

frame = pygame.Surface((320, 200))
session.draw(frame)
```

A sala começa em `(2.5, 2.5)` voltada para leste. Em 0,1 s a 1 unidade/s, o jogador percorre 0,1 unidade em `x`. O quadro fica disponível em `frame` para a aplicação decidir como apresentá-lo. Para atribuir imagens, passe um `SceneMaterials` com superfícies Pygame em `materials` ao criar a sessão ou chamar `run()` com mundo e jogador. [API e sessão](docs/arquitetura.md#29-api-pública-e-sessão-implementadas-em-m5-1-e-m5-2)

## Organização do repositório

| Local | Conteúdo |
|---|---|
| [`src/retro_fps/`](src/retro_fps/) | Pacote importável. Contém mundo e carregamento, movimento e colisões, câmera, raycasting, projeção, renderizador, sessão e executor Pygame. |
| [`examples/exploration/`](examples/exploration/) | Aplicação externa, instruções de uso e script de medição de desempenho. |
| [`maps/`](maps/) | Mapas da sala e do corredor, e associações de materiais do corredor. |
| [`assets/textures/`](assets/textures/) | Imagens PNG de faixas e quadriculado usadas na demonstração. |
| [`tests/`](tests/) | Testes de geometria, projeção, colisões, CLI, sessão e desenho. |
| [`docs/`](docs/) | Planejamento, contratos do projeto e registros de validação e aprendizagem. |
| [`pyproject.toml`](pyproject.toml) e [`requirements-dev.txt`](requirements-dev.txt) | Configuração do pacote e das ferramentas, e versões registradas para reprodução do ambiente. |

## Arquivos usados no desenvolvimento com IA

A assistência de IA foi usada para planejar tarefas, explicar algoritmos com exemplos pequenos, escrever código e testes e registrar resultados. O desenvolvedor definiu o escopo, escolheu soluções como o TOML de materiais e conferiu visualmente as entregas integradas. Estes arquivos orientaram esse trabalho e permitem acompanhar as decisões.

| Arquivo | Para que serve e como foi usado |
|---|---|
| [`AGENTS.md`](AGENTS.md) | Reúne instruções para a assistência no repositório. Orientou o uso de português nas explicações, inglês nos identificadores Python, mudanças pequenas e exemplos conferíveis antes dos algoritmos. |
| [`docs/missao.md`](docs/missao.md) | Define o objetivo de aprendizagem e o escopo da engine. Serviu de referência para preservar a exploração em primeira pessoa e usar Wolfenstein 3D como inspiração conceitual. |
| [`docs/roadmap.md`](docs/roadmap.md) | Organiza marcos, tarefas e critérios de aceitação. Guiou a divisão de M7 em materiais de parede, projeção de piso e teto e validação nos dois mapas. |
| [`docs/arquitetura.md`](docs/arquitetura.md) | Registra responsabilidades e contratos geométricos. A altura da câmera e a convenção de projeção descritas ali orientaram o reaproveitamento do cálculo do piso para o teto. |
| [`docs/formato_mapa.md`](docs/formato_mapa.md) | Define a grade, as coordenadas, os ângulos e o ponto inicial. Foi usado para derivar resultados de testes e manter os materiais em um arquivo complementar à geometria. |
| [`docs/fluxo_desenvolvimento.md`](docs/fluxo_desenvolvimento.md) | Define o GitHub Flow e os códigos locais. Orientou a criação de branches sobre a `main`, a identificação dos commits e o registro da revisão em PRs. |
| [`docs/validacao.md`](docs/validacao.md) | Registra contas, comandos, medidas e conferências. Os casos com raios, pixels e colisões permitem comparar o que era esperado com o que o código produziu. |
| [`docs/uso_ia.md`](docs/uso_ia.md) | Mantém o histórico da colaboração. Registra o pedido, as decisões, as contribuições da IA e as revisões do desenvolvedor em cada marco. |

## Verificação e desempenho

```sh
python -m pytest
python -m ruff check .
python -m ruff format --check .
python examples/exploration/benchmark.py
```

A medição usa o mesmo percurso na sala e no corredor em 320 × 200. Compara cores sólidas, paredes texturizadas e textura nas três superfícies. O tempo inclui a atualização e o desenho num quadro interno. Os FPS estimados vêm do tempo médio por quadro. A referência de 30 FPS corresponde a cerca de 33,3 ms. [Resultados e metodologia](docs/validacao.md#40-m7-4-e-m7-5--teto-e-validação-dos-materiais) · [Roteiro de conferência de M7](examples/exploration/README.md#conferência-de-m7-5)
