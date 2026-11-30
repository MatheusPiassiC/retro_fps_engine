# Demonstração de exploração

A demonstração importa o pacote instalado `retro_fps`. Ela escolhe um mapa, define as dimensões do perfil e entrega o cenário carregado a `run()`.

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

## Controles

- `W` e `S` avançam e recuam.
- `A` e `D` deslocam para os lados.
- As setas esquerda e direita giram a visão.
- `Escape` ou o botão de fechar encerram a sessão.
