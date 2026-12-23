# Orientações para agentes

- Mantenha a aplicação em `src/screenshot_saver` e os testes unitários correspondentes em `tests/unit/screenshot_saver`.
- Preserve a separação entre interface, seleção de área, captura, configuração e persistência de arquivos.
- Não sobrescreva capturas existentes; mantenha a numeração PNG e exiba falhas ao usuário.
- O suporte inicial é Linux/X11, não Wayland. Evite pressupor que coordenadas Qt e físicas sejam equivalentes em telas com escala diferente de 100%.
- Execute `uv sync` após mudanças de dependências e `uv run pytest -q` para os testes. A execução é feita com `uv run python main.py`.
- Atualize `docs/uso.md` quando o comportamento, os requisitos ou o modo de uso mudarem.
