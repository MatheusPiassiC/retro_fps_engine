# Demonstração de exploração

A demonstração importa o pacote instalado `retro_fps`. Ela escolhe um mapa, define as dimensões do perfil e entrega o cenário e a textura opcional a `run()`.

## Executar

Configure a `.venv` conforme o [README do projeto](../../README.md#preparação-do-ambiente). Na raiz do repositório, com a `.venv` ativa, execute um cenário por vez.

```sh
python examples/exploration/main.py maps/room.map
python examples/exploration/main.py maps/corridor.map --profile large
python examples/exploration/main.py --help
```

O caminho do mapa é obrigatório. Você pode usar qualquer arquivo que siga o [formato de mapa](../../docs/formato_mapa.md). Caminhos relativos partem do diretório atual. De outro diretório, use os caminhos absolutos do script e do mapa. Um arquivo inválido gera um diagnóstico antes da abertura da janela.

| Perfil | Janela | Imagem interna |
|---|---:|---:|
| `default` | 640 × 480 | 320 × 200 |
| `large` | 800 × 600 | 400 × 250 |

Escolha o perfil com `--profile`. `default` é usado quando a opção é omitida.

## Textura de parede — M6-3

Da raiz do repositório, com a `.venv` ativa, execute um mapa por vez usando a imagem de faixas incluída.

```sh
python examples/exploration/main.py maps/room.map --texture assets/textures/wall-stripes.png
python examples/exploration/main.py maps/corridor.map --texture assets/textures/wall-stripes.png
```

O PNG de 64 × 64 pixels foi criado para o projeto e reproduz as faixas usadas na conferência de M6-2. Para usar sua própria imagem, passe o caminho dela em `--texture`. Você pode salvá-la em `assets/textures/wall.png` ou indicar um caminho absoluto. Caminhos relativos partem do diretório atual. Uma imagem ausente ou inválida gera um diagnóstico com o caminho antes de abrir a janela. Omitir `--texture` desenha as paredes com cores sólidas.

## Materiais de parede — M7-1 e M7-2

Na raiz do repositório, abra o corredor com os materiais de exemplo.

```sh
.venv/bin/python examples/exploration/main.py maps/corridor.map --materials maps/corridor.materials.toml
```

No quadro inicial, a parede ao fundo tem faixas e o obstáculo à direita mostra a face norte quadriculada. Mantendo a direção inicial, segure `D` por cerca de um segundo para ficar de frente para a face oeste desse mesmo bloco. Ela usa as faixas da célula. Pressione `Escape` para fechar.

Associe os nomes às imagens em `[textures]`. Cada entrada `[[walls]]` indica uma parede com `cell = [x, y]` e um nome em `material`. Use `face` com `north`, `south`, `east` ou `west` para escolher outra imagem naquela face. O quadriculado de 64 × 64 pixels foi criado para a demonstração. [TOML do corredor](../../maps/corridor.materials.toml)

Coloque o TOML no diretório de execução, em um subdiretório dele ou na pasta `maps/` do repositório. Os caminhos de imagem dentro do TOML partem da pasta desse arquivo e também podem ser absolutos. As imagens referenciadas devem estar no diretório de execução, em seus subdiretórios ou em `assets/textures/` do repositório. A conferência considera o caminho final depois de resolver `..` e links simbólicos.

`--texture` pode ser usado junto para definir a imagem geral onde o TOML não atribui material. Com as duas opções omitidas, a demonstração usa cores sólidas.

## Piso por célula — M7-3

Use o mesmo comando do corredor. No centro da passagem, o piso quadriculado aparece mais perto e o piso de faixas aparece logo à frente dele. Avance, recue e gire para conferir se a transição acompanha a posição das células no mapa. Em regiões sem material, o piso usa a cor sólida.

Cada entrada `[[floors]]` associa uma célula livre a um nome da tabela `[textures]`. A escolha vale para todo o piso dessa célula.

```toml
[[floors]]
cell = [2, 1]
material = "checker"
```

## Controles

- `W` e `S` avançam e recuam.
- `A` e `D` deslocam para os lados.
- As setas esquerda e direita giram a visão.
- `Escape` ou o botão de fechar encerram a sessão.

## Conferência de M5-5

Execute cada mapa nos dois perfis. Feche cada janela antes de abrir a próxima.

```sh
python examples/exploration/main.py maps/room.map --profile default
python examples/exploration/main.py maps/room.map --profile large
python examples/exploration/main.py maps/corridor.map --profile default
python examples/exploration/main.py maps/corridor.map --profile large
```

1. Na sala, avance com `W` até a parede. O movimento deve parar com a parede à frente. Recue, gire e confira o deslocamento lateral com `A` e `D`.
2. No corredor, percorra a passagem superior e vire à direita para contornar o obstáculo. Aproxime-se de uma parede na diagonal e confira se o movimento desliza pelo eixo livre.
3. Confira as dimensões da tabela e a proporção da imagem. Cada perfil amplia a imagem interna por um fator de 2. As faixas pretas acima e abaixo medem 40 pixels em `default` e 50 em `large`.
4. Em `default`, encerre pelo botão de fechar. Em `large`, encerre com `Escape`. A janela deve se fechar e devolver o controle ao terminal.

## Conferência de M6-4

Abra os dois mapas, um por vez, com a imagem de faixas e o perfil padrão de 320 × 200. [Comandos para abrir os mapas](#textura-de-parede--m6-3)

1. Em cada mapa, olhe para a parede à frente e segure `W` até parar. A parede deve crescer na tela até as faixas do topo e da base saírem do quadro. Ao recuar com `S`, elas devem voltar.
2. Gire com as setas e use `A` e `D` para se deslocar. As faixas devem permanecer presas à parede. No corredor, siga pela passagem superior, vire à direita no fim e percorra o caminho ao lado do obstáculo. Confira que o movimento para quando encontra uma parede.
3. Encerre a sala com `Escape` e o corredor pelo botão de fechar. Cada janela deve devolver o controle ao terminal.

Para repetir a medição de M6-4, execute o comando abaixo na raiz do repositório. Ele usa a mesma sequência de movimentos para os dois modos e informa o custo de atualização e desenho por quadro em uma superfície de 320 × 200.

```sh
python examples/exploration/benchmark.py
```

O procedimento e os resultados de referência estão no registro de validação. [Medição de M6-4](../../docs/validacao.md#medição-em-320--200)
