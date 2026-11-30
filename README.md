# RetroFPS Engine

Projeto universitário de estudo para aprender a construir uma engine 2.5D em Python, com referência conceitual em Wolfenstein 3D.

A entrega mínima planejada é carregar um mapa externo e explorá-lo em primeira pessoa, com raycasting próprio e colisões. A engine deverá ser importável e reutilizável por aplicações diferentes; regras de jogo pertencem às aplicações.

## Estado atual

M0 a M6 foram concluídos no ambiente atual. O comando `python -m retro_fps maps/room.map` apresenta uma sala em perspectiva com movimento e colisões, com paredes em tons diferentes por orientação, teto e piso de cor sólida. O desenvolvedor confirmou as conferências visuais da sala e do corredor em M2-5/M2-6. A janela padrão mede 640 × 480 e apresenta a imagem interna de 320 × 200 ampliada para 640 × 400, centralizada com faixas pretas acima e abaixo. Escape ou o botão de fechar encerram a aplicação.

M3 concluído com testes e conferência visual de navegação na sala, corredor e cenário com obstáculo confirmada pelo desenvolvedor. M4 foi aprovado pelo desenvolvedor e integrado pelos PRs #15/#16, com tag `M4` em `8930134`. O comando principal lê o arquivo indicado, valida a grade e o volume inicial antes de abrir a janela. Os mapas em `maps/` são os cenários executáveis da demonstração; a sala em memória continua disponível para estudo e testes. A comparação controlada entre sala e corredor foi concluída em M2-6.

## Documentação

- [Missão](docs/missao.md)
- [Roadmap para revisão](docs/roadmap.md)
- [GitHub Flow, branches, marcos e tarefas](docs/fluxo_desenvolvimento.md)
- [Pilha tecnológica](docs/pilha_tecnologica.md)
- [Arquitetura e responsabilidades](docs/arquitetura.md)
- [Formato de mapa e coordenadas](docs/formato_mapa.md)
- [Validação explicada](docs/validacao.md)
- [Uso de IA e aprendizagem](docs/uso_ia.md)

## Preparação do ambiente

Python 3.12 é a versão de referência. Em M0-2 foram conferidas as versões instaladas no ambiente existente com Python 3.12.3 e Pop!_OS 24.04 LTS. Consulte o [registro do ambiente](docs/validacao.md#7-m0-2--versões-do-ambiente) para as evidências e limitações.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
python -m retro_fps maps/room.map
```

No Windows, a ativação do ambiente usa `.venv\Scripts\Activate.ps1` no PowerShell. A instalação exige acesso ao índice de pacotes. O último comando abre a sala com movimento e colisões e exige uma sessão gráfica disponível. Escape ou o botão de fechar encerram a aplicação.

### Instalação com as versões registradas

O arquivo [requirements-dev.txt](requirements-dev.txt) registra as versões das dependências instaladas em M0-2. Para usar essas versões, após criar e ativar o ambiente virtual conforme acima, substitua o comando de instalação por:

```sh
python -m pip install -c requirements-dev.txt -e '.[dev]'
```

O `pyproject.toml` define as dependências e os intervalos de compatibilidade; `-c` restringe a instalação às versões registradas. O pacote local continua editável. Python, pip e ferramentas usadas na construção do pacote não são fixados por esse arquivo.

Estas são instruções de reprodução; a instalação em um ambiente novo não foi executada em M0-2, por decisão do desenvolvedor.

### Configuração inicial

`WindowConfig`, em `retro_fps.config`, reúne dimensões em pixels, título, limite de quadros por segundo e cor RGB (três canais de 0 a 255). Os padrões são 640 × 480, título `RetroFPS Engine`, limite de 60 quadros por segundo e fundo azul `(40, 80, 120)`.

A chamada `run()` sem dados de cena preserva o modo anterior de fundo sólido. É possível fornecer outra configuração sem editar a coordenação:

```python
from retro_fps.config import WindowConfig
from retro_fps.engine import run

run(WindowConfig(width=800, height=600, frame_limit=30, background_color=(80, 40, 40)))
```

O título exibe `dt`, o intervalo medido em segundos, arredondado a três casas. O limite de frequência não garante uma taxa exata de quadros.

### Sala estática e resolução interna

`RenderConfig`, também em `retro_fps.config`, define `internal_width=320` e `internal_height=200`. Para apresentar a sala olhando para um canto:

```python
from math import pi
from retro_fps.camera import Camera
from retro_fps.config import RenderConfig
from retro_fps.engine import run
from retro_fps.study_world import create_study_world

run(
    world=create_study_world(),
    origin=(2.5, 2.5),
    camera=Camera(pi / 4),
    render_config=RenderConfig(),
)
```

Mundo, origem e câmera devem ser fornecidos juntos. A configuração de renderização exige uma cena. A ampliação preserva a proporção da imagem, usando faixas pretas no espaço restante. Essa chamada preserva a cena estática. O comando principal usa o modo móvel descrito abaixo.

### Movimento e colisões — M3

`python -m retro_fps maps/room.map` usa W/S para avançar/recuar, A/D para deslocar lateralmente e setas esquerda/direita para girar. Manter uma tecla pressionada mantém o comando; teclas opostas se cancelam. Velocidades padrão: 1 unidade/s e pi/2 rad/s. O mouse ainda não tem função. A diagonal mantém a mesma velocidade total do movimento reto; A/D não alteram o ângulo. A extensão WASD está implementada e testada, com conferência manual confirmada pelo desenvolvedor.

O jogador ocupa um círculo de raio padrão 0.2 unidade. Paredes e limites bloqueiam o círculo; resolver x e depois y permite deslizar. Um eixo bloqueado conserva a coordenada anterior, podendo deixar pequena folga. O início deve acomodar o círculo sem contato.

Cada atualização usa no máximo 0.1 segundo, descartando o excedente também para o giro. O deslocamento é subdividido em passos de até min(0.1, raio) unidade. Isso reduz saltos sobre paredes; não é detecção contínua de colisões. Girar e mover simultaneamente continua sendo uma aproximação dependente da subdivisão temporal.

```python
from retro_fps.engine import run
from retro_fps.player import PlayerState, MovementConfig
from retro_fps.study_world import create_study_world

run(
    world=create_study_world(),
    player=PlayerState((2.5, 2.5), 0),
    movement_config=MovementConfig(),
)
```

O modo móvel exige mundo e jogador, sem `origin` ou `camera` separados. `field_of_view` pode configurar a visão horizontal em radianos (padrão pi/3); ele e `movement_config` exigem jogador. A posição e o ângulo do jogador alimentam o desenho a cada quadro.

### Mapas externos — M4

Na raiz do repositório, com a `.venv` ativa:

```sh
python -m retro_fps maps/room.map
python -m retro_fps maps/corridor.map
python -m retro_fps --help
```

Feche uma janela antes de abrir a próxima. O caminho agora é obrigatório: `python -m retro_fps` sem argumentos mostra o uso e termina com código 2. Caminhos relativos são resolvidos a partir do diretório atual; fora do projeto, forneça um caminho absoluto. Os arquivos de exemplo pertencem ao repositório, não são procurados automaticamente dentro do pacote instalado.

`room.map` é a sala 5 × 5; `corridor.map` é 8 × 5 com obstáculos internos. Erros exibem caminho e linha quando localizáveis, terminando antes de abrir a janela. Editar um arquivo válido só muda a cena na próxima execução; não há recarga durante a janela. Sintaxe em [formato de mapa](docs/formato_mapa.md).

Para carregar pela biblioteca sem teclado ou janela, use a API pública de `retro_fps`.

```python
from retro_fps import MovementConfig, load_map

movement = MovementConfig(radius=0.2)
scene = load_map("maps/room.map", movement_config=movement)
print(scene.world.width, scene.world.height, scene.player)
```

Use `scene.world`, `scene.player` e a mesma `movement` ao chamar `run`. O arquivo usa graus; o estado retornado usa radianos. As funções de estudo e o modo estático continuam disponíveis, mas o comando principal não constrói mais o mundo em memória.

### Sessão controlada pela aplicação — M5-1 e M5-2

Com `scene` e `movement` do exemplo anterior, a aplicação escolhe um comando e o tempo em segundos.

```python
from retro_fps import MovementCommand, Session

session = Session(scene.world, scene.player, movement_config=movement)
state = session.update(MovementCommand(forward=1), 0.1)
print(state.position)  # Aproximadamente (2.6, 2.5) na sala.
```

A sala começa em `(2.5, 2.5)` voltada para leste. A 1 unidade por segundo, um passo de 0,1 s avança 0,1 unidade em x. `session.player` fornece o estado atual. Carregar o mapa e atualizar a sessão são operações independentes de Pygame.

Quando quiser a imagem, forneça uma superfície Pygame. O tamanho da superfície define a resolução do desenho. O aplicativo decide quando apresentar o quadro na janela.

```python
import pygame

surface = pygame.Surface((320, 200))
session.draw(surface)
```

Para delegar o ciclo da janela, use `run()` de `retro_fps.engine`. O executor traduz o teclado em comandos e usa a mesma sessão. O contrato completo está na [arquitetura](docs/arquitetura.md#29-api-pública-e-sessão-implementadas-em-m5-1-e-m5-2).

### Demonstração externa — M5-3 e M5-4

A aplicação de exploração escolhe o cenário e as dimensões, carrega o mapa pela API pública e usa `run()` para exibir a cena. Com o ambiente configurado, execute na raiz do repositório.

```sh
python examples/exploration/main.py maps/corridor.map --profile large
```

Os perfis, controles e caminhos estão no [README do exemplo](examples/exploration/README.md).

### Textura de parede opcional — M6-1 e M6-2

Carregue a imagem no código da aplicação e forneça a superfície ao criar a sessão. Com `scene` já carregado, você pode usar a imagem de faixas do repositório.

```python
import pygame

from retro_fps import Session

texture = pygame.image.load("assets/textures/wall-stripes.png")
session = Session(scene.world, scene.player, wall_texture=texture)
```

Para delegar a janela, use `run(world=scene.world, player=scene.player, wall_texture=texture)`. O modo padrão usa cores sólidas. O roteiro de conferência gera uma imagem em memória e pode ser executado com qualquer um dos dois mapas de exemplo. [Conferência visual de M6-1 e M6-2](docs/validacao.md#conferência-visual-com-faixas)

Em M6-3, a demonstração de exploração passou a aceitar um caminho de imagem por `--texture`. [Comandos para a sala e o corredor](examples/exploration/README.md#textura-de-parede--m6-3)

M7-1 e M7-2 acrescentam texturas por célula e por face. A demonstração pode ler as associações em um TOML complementar com `--materials`. [Exemplo com dois materiais no corredor](examples/exploration/README.md#materiais-de-parede--m7-1-e-m7-2)

M7-3 usa o mesmo TOML para atribuir texturas ao piso de células livres. [Conferência do piso](examples/exploration/README.md#piso-por-célula--m7-3)

## Verificação

```sh
python -m pytest
python -m ruff check .
python -m ruff format --check .
```

A suíte cobre mundo, sala, raios, câmera, projeção, desenho, loop, comandos, movimento, colisões, análise de mapas, arquivos, linha de comando e controle da sessão pela API pública. As verificações incluem volume, contato, cantos, deslizamento, descarte de tempo e subdivisão espacial. As versões instaladas estão registradas em `requirements-dev.txt` e os resultados por tarefa, na [validação](docs/validacao.md).

## Próximo passo

M6 concluiu as texturas de parede na sala e no corredor, com conferência visual aprovada e medição em 320 × 200. [Validação de M6-4](docs/validacao.md#37-m6-4--navegação-texturizada-e-desempenho)

A próxima tarefa após a integração de M7-3 é M7-4, a projeção das texturas do teto. [Roadmap](docs/roadmap.md)
