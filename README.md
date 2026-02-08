# 🚀 Stride Manual MCP — Release 1

![Release](https://img.shields.io/badge/release-v1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![MCP](https://img.shields.io/badge/MCP-enabled-success)
![VS Code](https://img.shields.io/badge/VS%20Code-Copilot%20Agent-informational)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

**Stride Manual MCP** é um **MCP Server em Python** que permite ao **GitHub Copilot (VS Code)** consultar diretamente o **manual oficial da engine Stride (PDF)** durante o desenvolvimento.

Ele transforma o manual em **contexto ativo de programação**, reduzindo erros de API, lifecycle e uso incorreto da engine.

---

## 📦 Release 1 — O que está incluído

- ✅ Indexação completa do manual Stride (PDF)
- ✅ Banco SQLite com busca textual (FTS5)
- ✅ MCP Server via `stdio`
- ✅ Integração com VS Code + Copilot Agent
- ✅ Ferramentas MCP:
  - `manual_search`
  - `manual_get_page`
  - `manual_get_pages`
- ✅ Documentação completa de uso

---

## 🎯 Objetivo

Evitar que a IA:
- “chute” APIs da engine  
- invente ciclos de vida  
- use padrões errados de scripts  

E forçar o Copilot a:
- consultar o manual
- confirmar a API
- **só então gerar código**

---

## 🧠 O que esse MCP faz

- Lê o manual do Stride (PDF)
- Indexa página por página
- Permite buscas rápidas no conteúdo
- Expõe ferramentas MCP para o Copilot usar como fonte de verdade

⚠️ **Importante**  
O MCP **não gera código sozinho**.  
Ele apenas fornece contexto.  
Quem cria/edita arquivos é o **Copilot Agent**.

---

## 📁 Estrutura do repositório

```text
.
├─ tools/
│  └─ stride-manual-mcp/
│     ├─ manual.pdf
│     ├─ build_index.py
│     ├─ server.py
│     ├─ requirements.txt
│     └─ stride_manual.db   # gerado automaticamente
│
└─ .vscode/
   └─ mcp.json

🧩 Requisitos

Python 3.10 ou superior

VS Code

GitHub Copilot (com Copilot Chat habilitado)

Projeto configurado com Stride Engine

⚙️ Instalação
1. Criar e ativar o virtual environment
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

2. Instalar dependências
pip install -r tools/stride-manual-mcp/requirements.txt

3. Gerar o índice do manual

Coloque o manual do Stride em:

tools/stride-manual-mcp/manual.pdf


Execute:

python tools/stride-manual-mcp/build_index.py


Saída esperada:

Indexando... 50/1224
Indexando... 100/1224
...
OK. DB gerado em: stride_manual.db

🔌 Configuração do VS Code (MCP)

Crie o arquivo .vscode/mcp.json:

{
  "servers": {
    "stride-manual": {
      "command": "python",
      "args": ["tools/stride-manual-mcp/server.py"]
    }
  }
}


Depois disso:

Feche o VS Code

Abra novamente o projeto

Abra o Copilot Chat

Ative o Agent Mode

Clique no ícone de ferramentas 🔧

Verifique se aparece: stride-manual

✅ Testes rápidos
Verificar se o banco foi gerado
ls tools/stride-manual-mcp/stride_manual.db

Testar busca direta no banco
python - << EOF
import sqlite3
con = sqlite3.connect("tools/stride-manual-mcp/stride_manual.db")
rows = con.execute(
    "SELECT page FROM pages WHERE text LIKE '%SyncScript%' LIMIT 5"
).fetchall()
print(rows)
EOF


Se retornar páginas, o índice está funcionando.

🤖 Como usar com o Copilot (forma correta)

Sempre force o uso do manual nos prompts.

Exemplo — Script básico

Antes de escrever qualquer código, use manual_search para localizar no manual como funciona um SyncScript.
Depois use manual_get_page para buscar a página relevante.
Só então gere o script.

Exemplo — Movimento com Input

Use o manual do Stride para confirmar como acessar Input em um SyncScript.
Depois gere um script de movimento WASD pronto para colar no projeto.

Exemplo — Carregamento de assets

Use o manual para confirmar como carregar um Model com Content.Load
e instanciar uma Entity na cena.
Gere o código completo.

🧠 Boas práticas

Sempre comece prompts com:

“Use o manual para confirmar a API antes de gerar código”

Combine este MCP com:

IntelliSense do Stride

código real do projeto

Use o MCP como documentação viva, não como autocomplete

🔮 Roadmap

workspace_grep (busca no código do projeto)

Indexação da API Reference do Stride

Templates automáticos de scripts

Cache inteligente por contexto

Release 2 com múltiplas fontes (manual + API)

📜 Licença

MIT — uso livre para projetos pessoais e profissionais.
O manual do Stride pertence aos seus respectivos autores.

🧠 Por que isso funciona

Porque a IA deixa de imaginar como a engine funciona
e passa a consultar a documentação real antes de programar.

Isso transforma o manual em contexto vivo de desenvolvimento.