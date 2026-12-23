# Screenshot Saver

## Requisitos

- Linux com sessão X11, suporte à plataforma Qt `xcb` e compositor de janelas para exibir a sobreposição transparente.
- Escala de tela 100% em todos os monitores: a aplicação recusa telas em que o Qt informa uma proporção de pixels diferente de 1.
- Para executar pelo código-fonte ou gerar o build: Python 3.12 ou superior e [uv](https://docs.astral.sh/uv/).
- Bibliotecas de sistema exigidas pelo plugin Qt XCB. Sua instalação varia conforme a distribuição Linux.

Wayland, inclusive aplicativos executados sob XWayland, não é suportado nesta versão. Em uma sessão Wayland, entre em uma sessão X11 para usar o aplicativo.

No Ubuntu, se o Qt informar que não consegue carregar o plugin `xcb` por falta de `libxcb-cursor`, instale o pacote `libxcb-cursor0` com o gerenciador de pacotes do sistema.

## Instalação e execução

Na raiz do projeto:

```bash
uv sync
uv run python main.py
```

Como atalho, use `make run` para executar o aplicativo com `uv`.

## Build e instalação local

Em uma máquina Linux compatível com a máquina de destino, use `make install` para sincronizar as dependências, gerar o executável e instalá-lo localmente.

Para executar essas etapas manualmente, gere o executável:

```bash
uv sync
uv run pyinstaller --clean --noconfirm screenshot-saver.spec
```

O arquivo único é `dist/screenshot-saver`. Ele pode ser copiado e executado fora do projeto, sem Python ou uv na máquina de destino. O build é específico para Linux e sua arquitetura; bibliotecas de sistema necessárias ao Qt/XCB, sessão X11, compositor e escala de 100% continuam sendo requisitos. A compatibilidade com outras distribuições ou versões de bibliotecas do sistema não é garantida.

Para instalar o executável, o ícone e uma entrada no menu de aplicativos para o usuário atual, sem sudo, execute na raiz do projeto após gerar o build:

```bash
bash scripts/install-local.sh
```

O instalador usa `XDG_DATA_HOME` ou, se não definido, `~/.local/share`. Os arquivos ficam em `screenshot-saver/` e o lançador em `applications/screenshot-saver.desktop` dentro desse diretório. A instalação pode ser repetida após gerar um novo build. Depois dela, o aplicativo pode ser aberto pelo menu ou pelo executável instalado, sem acesso ao projeto. A atualização do menu depende do ambiente desktop.

## Como usar

1. Selecione uma pasta existente e clique em **Continuar**. A última pasta escolhida aparece preenchida na próxima abertura; se ela ainda existir, o aplicativo abre diretamente na tela de captura. Se a pasta tiver sido removida, a tela de configurações é exibida com um aviso para escolher outro destino.
2. Na tela de captura, arraste as bordas do retângulo azul para posicioná-lo e arraste seu canto inferior direito para ajustar o tamanho. Cliques e arrastos no interior passam para a janela atrás do retângulo. Use o botão de olho ao lado de **Tirar foto** para ocultar ou mostrar o retângulo; ocultá-lo não altera a área selecionada. A última posição e o tamanho ficam salvos para a próxima execução; se a área não couber em nenhuma tela, ela volta ao centro da tela atual no tamanho padrão.
3. Opcionalmente, informe um sufixo para o nome do arquivo e clique em **Tirar foto**. A captura usa a área selecionada mesmo que o retângulo esteja oculto. O último sufixo informado fica salvo para a próxima execução. O aplicativo oculta suas janelas enquanto captura a área e informa o caminho salvo na barra inferior.
4. Repita as capturas, abra o menu no topo e selecione **Configuração** para escolher outro destino, ou selecione **Exportar** para gerar um PDF das imagens da pasta atual.

O retângulo precisa ficar dentro dos limites da área de trabalho X11. Em configurações com monitores separados por espaços vazios, evite selecionar essas regiões sem tela. O aplicativo depende do gerenciador de janelas e do compositor para ocultar e apresentar corretamente as janelas.

Sem sufixo, as imagens são salvas como `000001.png`, `000002.png` e assim por diante. Com o sufixo `teste do arquivo`, por exemplo, o nome é `000001_teste do arquivo.png`. O último sufixo é restaurado quando o aplicativo é aberto novamente. O sufixo não pode conter `/` nem o caractere nulo.

O próximo número é calculado a partir do maior nome PNG numérico com pelo menos seis dígitos existente na pasta, com ou sem sufixo. Outros nomes são ignorados; a numeração pode ultrapassar seis dígitos. Arquivos existentes nunca são sobrescritos. Erros de captura ou de acesso à pasta são exibidos na tela.

Na tela **Exportar**, o formato inicial disponível é PDF. Clique em **Exportar** para salvar `screenshot-saver-export.pdf` na pasta selecionada. O PDF inclui apenas capturas PNG numeradas pelo Screenshot Saver, em ordem numérica, com uma captura por página A4 e proporção preservada. Uma exportação substitui um PDF anterior com esse nome, sem alterar as imagens originais. Se não houver capturas para exportar ou ocorrer uma falha de leitura ou gravação, a aplicação informa o erro.

## Testes

Use `make test` para executar os testes. O comando equivalente é:

```bash
uv run pytest -q
```

Os testes de interface usam a plataforma Qt offscreen; também é importante verificar o comportamento visual em uma sessão X11 com compositor.
