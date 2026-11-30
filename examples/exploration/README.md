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
