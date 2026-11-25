# 🎮 Jogo UFRPE

Um jogo de exploração e batalhas inspirado em **Pokémon HeartGold e SoulSilver**.
Feito em Python com pygame-ce; os mapas são criados no Tiled.

## O que dá para fazer

- Explorar os mapas do campus e entrar em outros lugares.
- Encontrar criaturas no mato e desafiar treinadores.
- Lutar, capturar criaturas e montar sua equipe.
- Salvar o progresso e continuar depois.

## Como jogar

| Tecla | Ação |
| --- | --- |
| Setas ou WASD | Andar e mover a seleção |
| Z, Enter ou Espaço | Conversar, confirmar e avançar falas |
| X ou Tab | Abrir o menu |
| X, Backspace ou Esc | Voltar |
| G | Mostrar ou esconder a grade e as áreas de encontro |
| M | Ligar ou desligar o som |
| Esc | Sair durante a exploração |

## Rodar pelo código

É necessário ter Python instalado.

**Windows (PowerShell):**

```powershell
py -m pip install -r requirements.txt
py main.py
```

**Linux ou macOS:**

```bash
python3 -m pip install -r requirements.txt
python3 main.py
```

## Gerar o executável

Instale as dependências do jogo e do empacotador e rode o script de construção:

**Windows:**

```powershell
py -m pip install -r requirements.txt -r requirements-build.txt
py construir.py
```

**Linux ou macOS:**

```bash
python3 -m pip install -r requirements.txt -r requirements-build.txt
python3 construir.py
```

O resultado padrão fica em `dist/JogoUFRPE`. Para criar um único arquivo, use:

```powershell
py construir.py --um-arquivo
```

No Linux ou macOS, use `python3 construir.py --um-arquivo`. Construa o jogo no mesmo sistema em que ele será distribuído.

## Mapa do projeto

| Pasta ou arquivo | O que contém |
| --- | --- |
| `batalha/` | Regras, estado e desenho das batalhas |
| `mundo/` | Mapas, personagens, movimento, encontros e estados de exploração |
| `interface/` | Menus, caixas de diálogo e fonte do jogo |
| `assets/` | Imagens, sprites e sons |
| `mapas/` | Mapas editáveis no Tiled, em formato `.tmj` |
| `dados/` | Arquivos JSON de criaturas, golpes, personagens, encontros e configurações |
| `main.py` | Ponto de entrada do jogo |
| `jogo.py` | Criação do jogo e laço principal |
| `config.py` | Tamanho da tela, teclas, cores e caminhos de recursos |
| `dados.py` | Leitura dos arquivos JSON |
| `criaturas.py` | Dados e estado das criaturas durante o jogo |
| `salvamento.py` | Gravação, leitura e exclusão do save |
| `audio.py` | Música e efeitos sonoros |
| `construir.py` | Criação do executável com PyInstaller |

## Save

O progresso fica separado dos arquivos do jogo:

- **Windows:** `%APPDATA%\JogoUFRPE\jogo.json`
- **macOS:** `~/Library/Application Support/JogoUFRPE/jogo.json`
- **Linux:** `$XDG_DATA_HOME/jogo-ufrpe/jogo.json`; se a variável não existir, `~/.local/share/jogo-ufrpe/jogo.json`

Para apagar um save, abra o menu inicial, escolha **APAGAR SAVE** e confirme.
