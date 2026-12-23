# Screenshot Saver

## Requisitos

- Linux com sessão X11, suporte à plataforma Qt `xcb` e compositor de janelas para exibir a sobreposição transparente.
- Escala de tela 100% em todos os monitores: a aplicação recusa telas em que o Qt informa uma proporção de pixels diferente de 1.
- Python 3.12 ou superior e [uv](https://docs.astral.sh/uv/).
- Bibliotecas de sistema exigidas pelo plugin Qt XCB. Sua instalação varia conforme a distribuição Linux.

Wayland, inclusive aplicativos executados sob XWayland, não é suportado nesta versão. Em uma sessão Wayland, entre em uma sessão X11 para usar o aplicativo.

No Ubuntu, se o Qt informar que não consegue carregar o plugin `xcb` por falta de `libxcb-cursor`, instale o pacote `libxcb-cursor0` com o gerenciador de pacotes do sistema.

## Instalação e execução

Na raiz do projeto:

```bash
uv sync
uv run python main.py
```

## Como usar

1. Selecione uma pasta existente e clique em **Continuar**. A última pasta escolhida aparece preenchida na próxima abertura.
2. Na tela de captura, arraste o retângulo azul para posicioná-lo e arraste seu canto inferior direito para ajustar o tamanho. A última posição e o tamanho ficam salvos para a próxima execução; se a área não couber em nenhuma tela, ela volta ao centro da tela atual no tamanho padrão.
3. Opcionalmente, informe um sufixo para o nome do arquivo e clique em **Tirar foto**. O aplicativo oculta suas janelas enquanto captura a área e informa o caminho salvo na barra inferior.
4. Repita as capturas ou clique em **Alterar pasta** para escolher outro destino.

O retângulo precisa ficar dentro dos limites da área de trabalho X11. Em configurações com monitores separados por espaços vazios, evite selecionar essas regiões sem tela. O aplicativo depende do gerenciador de janelas e do compositor para ocultar e apresentar corretamente as janelas.

Sem sufixo, as imagens são salvas como `000001.png`, `000002.png` e assim por diante. Com o sufixo `teste do arquivo`, por exemplo, o nome é `000001_teste do arquivo.png`. O texto é mantido entre capturas até ser alterado ou o aplicativo ser fechado. O sufixo não pode conter `/` nem o caractere nulo.

O próximo número é calculado a partir do maior nome PNG numérico com pelo menos seis dígitos existente na pasta, com ou sem sufixo. Outros nomes são ignorados; a numeração pode ultrapassar seis dígitos. Arquivos existentes nunca são sobrescritos. Erros de captura ou de acesso à pasta são exibidos na tela.

## Testes

```bash
uv run pytest -q
```

Os testes de interface usam a plataforma Qt offscreen; também é importante verificar o comportamento visual em uma sessão X11 com compositor.
