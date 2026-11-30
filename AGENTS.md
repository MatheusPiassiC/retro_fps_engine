# Orientações para assistência ao projeto

## Objetivo

Este é um projeto universitário de aprendizagem. Não presumir conhecimento prévio de computação gráfica. Explicar os conceitos e os resultados esperados com exemplos pequenos antes de incorporar algoritmos centrais.

## Escopo e arquitetura

- Seguir `docs/roadmap.md`. M0 a M4 foram concluídos no ambiente atual com testes e conferência visual confirmada pelo desenvolvedor. M5 está implementado e verificado por testes, com conferência visual aprovada e integração por PR em andamento.
- Usar Wolfenstein 3D como referência conceitual, dentro dos limites de `docs/missao.md`.
- Manter regras de jogo fora de `src/retro_fps/`. O núcleo não importa exemplos.
- Manter mundo, carregamento, raycasting e colisões independentes da inicialização gráfica.
- Não adicionar engines prontas, bibliotecas de raycasting ou novas dependências sem justificativa concreta.
- Evitar abstrações antecipadas e alterações extensas que dificultem a revisão.

## Convenções

- Documentação e explicações em português; identificadores Python em inglês.
- Coordenadas, unidades, ângulos e volume seguem `docs/formato_mapa.md` e `docs/arquitetura.md`.
- Novas decisões devem explicitar se são propostas ou comportamentos implementados.
- Manter mudanças pequenas e atualizar documentos afetados, sem duplicar especificações.

## Fluxo de desenvolvimento

- Seguir GitHub Flow conforme `docs/fluxo_desenvolvimento.md`, com branches curtas por feature ou mudança coesa e integração por PR.
- Identificar tarefas e atualizações pelo código local do roadmap: `M0-1` é a primeira tarefa do Marco 0; `M0-2` é a segunda.
- As issues são apenas descrições locais de tarefas; não exigir criação de issues ou milestones no GitHub. Os códigos locais não representam números do GitHub.
- Usar branches como `feat/m0-3-create-pygame-window` e referências como `[M0-3]` em commits e PRs.
- Nos nomes de branch, usar `<tipo>/m<marco>-<tarefa>-<descricao-em-ingles>`, com `m` minúsculo e descrição específica em inglês, com palavras minúsculas separadas por hífens, sem espaços, sublinhados, parênteses ou colchetes.
- Para reunir tarefas do mesmo marco em uma mudança coesa, listar seus números em ordem crescente: `feat/m0-4-5-add-frame-timing-and-window-config`. Os números indicam tarefas incluídas, não um intervalo. Usar referências explícitas como `[M0-4, M0-5]` em commits que abranjam ambas e no PR, conforme `docs/fluxo_desenvolvimento.md`.
- Antes da integração, conferir critérios da tarefa, verificações pertinentes e documentação. Registrar referências no histórico de aprendizado e validação.

## Verificação

Após instalar o ambiente conforme o README, usar `python -m pytest`, `python -m ruff check .` e `python -m ruff format --check .` conforme o escopo da mudança.

O ciclo da janela, a configuração inicial, o desenho de cor sólida, as consultas do mundo, a sala temporária em memória o percurso de raios, a câmera, a projeção e o desenho da sala estática estão implementados; estado, comandos, movimento WASD e colisões com volume circular, deslizamento e subdivisão estão implementados. M3-1 a M3-7 concluídos, incluindo validação consolidada de navegação. O carregador de mapas está implementado e testado, com revisão e conferência manual de M4 aprovadas pelo desenvolvedor. A suíte contém testes comportamentais de mundo, sala, raios, câmera, projeção, desenho, loop, movimento, colisões, análise de mapas, leitura de arquivos e linha de comando. As conferências visuais de M2-5/M2-6 e do movimento e colisões de M3 foram confirmadas pelo desenvolvedor. Não declarar funcionalidades validadas por verificar apenas imports ou sintaxe. Ao implementar, explicar por que o resultado de cada teste relevante é esperado, usando casos independentes do algoritmo.

Registrar contribuições relevantes de IA em `docs/uso_ia.md`. Não tratar desconhecimento do desenvolvedor como aprovação automática de decisões.
