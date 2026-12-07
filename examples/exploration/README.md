# Demonstração de exploração

A demonstração importa o pacote instalado `retro_fps`. Ela escolhe um mapa, define as dimensões do perfil e entrega o cenário e os materiais opcionais a `run()`.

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
| `presentation` | 1280 × 720 | 256 × 144 |

Escolha o perfil com `--profile`. `default` é usado quando a opção é omitida.

## Fortaleza de Basalto

O exemplo reúne corredores estreitos, um salão com pilares e materiais próprios de parede, piso e teto. Da raiz do repositório, com a `.venv` ativa, execute o comando abaixo.

```sh
python examples/exploration/main.py maps/fortress.map \
  --materials maps/fortress.materials.toml \
  --texture assets/textures/fortress/basalt-wall.png \
  --profile presentation
```

A janela fixa amplia a imagem por um fator de 5. Por exemplo, um pixel vermelho do tapete ocupa um bloco de 5 × 5 pixels na janela. A engine calcula um raio para cada uma das 256 colunas internas.

### Roteiro de apresentação

1. Siga o tapete vinho com `W`. Observe a placa com a bússola à esquerda da entrada. Ao chegar ao salão, confira a transição da pedra para os painéis de madeira e a mudança do teto para vigas.
2. No fim do tapete, entre os pilares, gire à direita com a seta e avance pela passagem. Na sala de serviço, siga até a grade de aço para demonstrar a colisão. A passagem ocupa células livres (`0`) da grade do mapa. A imagem de aço cobre a face de uma célula sólida (`1`).
3. Recue com `S` até alinhar com a abertura à direita da sala. Gire à direita e siga pelo corredor de retorno. Vire à direita no fim para chegar à entrada. Pressione `Escape` para encerrar.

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
python examples/exploration/main.py maps/corridor.map --materials maps/corridor.materials.toml
```

No quadro inicial, a parede ao fundo tem faixas e o obstáculo à direita mostra a face norte quadriculada. Mantendo a direção inicial, segure `D` por cerca de um segundo para ficar de frente para a face oeste desse mesmo bloco. Ela usa as faixas da célula. Pressione `Escape` para fechar.

Associe os nomes às imagens em `[textures]`. Cada entrada `[[walls]]` indica uma parede com `cell = [x, y]` e um nome em `material`. Use `face` com `north`, `south`, `east` ou `west` para escolher outra imagem naquela face. O quadriculado de 64 × 64 pixels foi criado para a demonstração. [TOML do corredor](../../maps/corridor.materials.toml)

Coloque o TOML no diretório de execução, em um subdiretório dele ou na pasta `maps/` do repositório. Os caminhos de imagem dentro do TOML partem da pasta desse arquivo e também podem ser absolutos. As imagens referenciadas devem estar no diretório de execução, em seus subdiretórios ou em `assets/textures/` do repositório. A conferência considera o caminho final depois de resolver `..` e links simbólicos.

`--texture` pode ser usado junto para definir a imagem geral onde o TOML não atribui material. Com as duas opções omitidas, a demonstração usa cores sólidas.

## Piso por célula — M7-3

No quadro inicial do corredor, o piso quadriculado aparece mais perto no centro da passagem e o piso de faixas aparece logo à frente dele. Cada entrada `[[floors]]` associa todo o piso de uma célula livre a um nome da tabela `[textures]`. Em regiões sem material, o piso usa a cor sólida.

```toml
[[floors]]
cell = [2, 1]
material = "checker"
```

## Teto por célula — M7-4

O teto da mesma célula pode usar outra imagem do catálogo. No quadro inicial, as faixas ficam acima do piso quadriculado. Mais adiante, o teto fica quadriculado sobre o piso de faixas. Cada entrada `[[ceilings]]` indica uma célula livre. Nas áreas sem material, aparece o teto azul.

```toml
[[ceilings]]
cell = [2, 1]
material = "stripes"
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

O percurso medido em M6-4 foi reaproveitado na comparação de M7-5. [Resultado original de M6-4](../../docs/validacao.md#medição-em-320--200)

## Conferência de M7-5

Abra o corredor com o TOML. Use o perfil padrão para comparar com a medição de 320 × 200.

```sh
python examples/exploration/main.py maps/corridor.map --materials maps/corridor.materials.toml
```

1. No quadro inicial, confira as faixas da parede ao fundo e o quadriculado à direita. No centro, o trecho de piso quadriculado fica sob as faixas do teto. Mais ao fundo, os materiais se invertem.
2. Avance com `W`, recue com `S` e gire com as setas. As texturas devem acompanhar cada célula. A parede deve cobrir os trechos de piso e teto atrás dela. Use `A` ou `D` para observar a borda entre as imagens de lado.
3. Avance até a parede ao fim da passagem. O movimento deve parar. Gire à direita e siga ao lado do obstáculo para conferir a mudança de material ao virar a esquina. Feche com `Escape`.
4. Abra a sala e o corredor com os comandos abaixo. Confira as cores sólidas de parede, piso e teto, avance até a parede e tente se deslocar lateralmente. Feche pelo botão da janela.

```sh
python -m retro_fps maps/room.map
python -m retro_fps maps/corridor.map
```

Na raiz do repositório, execute a medição para comparar cores sólidas, paredes texturizadas e as três superfícies texturizadas. O script usa o mesmo percurso por mapa e mede a atualização e o desenho em 320 × 200.

```sh
python examples/exploration/benchmark.py
```

Compare a média e o P95 com o tempo de referência de 33,3 ms por quadro. [Medição de M7-5](../../docs/validacao.md#medição-dos-materiais-em-320--200)
