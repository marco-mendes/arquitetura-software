# Repositório e commits no GitHub

O projeto integrador é entregue em um repositório público do GitHub criado por você no início da disciplina. O histórico de commits mostra como a arquitetura evoluiu de uma entrega para a outra, por isso cada artefato recebe um commit próprio e cada entrega concluída recebe uma tag.

## Preparação do computador

O [Módulo 0 das ODAs](https://aulas-marco.github.io/odas-arquitetura-software/modulo-0/) instala o Git e o VS Code em Windows, macOS e Linux. Quem já concluiu o Módulo 0 pode seguir direto para a configuração do Git.

1. Crie uma conta gratuita em [github.com](https://github.com/) com um nome de usuário que você aceite mostrar a outras pessoas.
2. Abra um terminal e confira a instalação do Git com o comando abaixo, que deve exibir a versão instalada.

```bash
git --version
```

3. Informe ao Git o nome e o e-mail que vão aparecer nos commits. Use o mesmo e-mail cadastrado no GitHub para que os commits apareçam ligados à sua conta.

```bash
git config --global user.name "Seu Nome"
git config --global user.email "seu-email@exemplo.com"
git config --global init.defaultBranch main
```

4. Autorize o computador a enviar commits para o GitHub. O caminho mais simples é instalar o [GitHub CLI](https://cli.github.com/) e executar o comando abaixo, respondendo `GitHub.com`, `HTTPS` e `Login with a web browser`.

```bash
gh auth login
```

Quem preferir não instalar o GitHub CLI pode entrar na conta do GitHub pelo VS Code, no ícone de contas da barra lateral. O Git usa essa autorização no primeiro `git push`.

## Criação do repositório

Crie o repositório `loja-aurora-arquitetura` pelo GitHub CLI com o comando abaixo, que cria o repositório público e faz a cópia local na pasta atual.

```bash
gh repo create loja-aurora-arquitetura --public --clone
cd loja-aurora-arquitetura
```

Quem não usa o GitHub CLI cria o repositório pela página [github.com/new](https://github.com/new) com a visibilidade *Public* e sem arquivos iniciais. Em seguida, copia o repositório para o computador com o endereço exibido pelo GitHub.

```bash
git clone https://github.com/SEU-USUARIO/loja-aurora-arquitetura.git
cd loja-aurora-arquitetura
```

## Estrutura inicial e primeiro commit

A estrutura do repositório tem uma pasta por entrega e a pasta `adr/` com os registros de decisão de todas as entregas. Crie as pastas com os comandos abaixo no Git Bash, no terminal do macOS ou no terminal do Linux.

```bash
mkdir adr entrega-1-estilos entrega-2-apis entrega-3-servicos
mkdir entrega-4-governanca entrega-5-eventos entrega-6-nuvem
```

No PowerShell do Windows, o comando equivalente cria as mesmas sete pastas.

```powershell
"adr","entrega-1-estilos","entrega-2-apis","entrega-3-servicos","entrega-4-governanca","entrega-5-eventos","entrega-6-nuvem" | ForEach-Object { New-Item -ItemType Directory -Name $_ }
```

Como o Git não guarda pastas vazias, cada pasta recebe um `README.md` com o título da entrega, que será completado quando a entrega for feita. A raiz recebe o `README.md` do projeto, o índice dos ADRs em `adr/README.md` e o arquivo `.gitignore`.

O `README.md` da raiz começa com o conteúdo abaixo.

```markdown
# Loja Aurora - arquitetura do backend

Projeto integrador da disciplina de Arquitetura de Backend.

| Entrega | Pasta | ADR | Situação |
| --- | --- | --- | --- |
| 1 · Estilos arquiteturais | entrega-1-estilos/ | ADR-001 | não iniciada |
| 2 · APIs | entrega-2-apis/ | ADR-002 | não iniciada |
| 3 · Serviços | entrega-3-servicos/ | ADR-003 | não iniciada |
| 4 · Governança | entrega-4-governanca/ | ADR-004 | não iniciada |
| 5 · Eventos | entrega-5-eventos/ | ADR-005 | não iniciada |
| 6 · Nuvem | entrega-6-nuvem/ | ADR-006 | não iniciada |
```

O `.gitignore` impede que dependências, arquivos de compilação e segredos entrem no repositório. O conteúdo abaixo cobre as linguagens mais usadas nas POCs.

```text
.env
*.env
.venv/
__pycache__/
node_modules/
bin/
obj/
target/
vendor/
.idea/
.DS_Store
```

Grave o primeiro commit e envie a estrutura para o GitHub com os comandos abaixo.

```bash
git add .
git commit -m "chore: estrutura inicial do projeto integrador"
git push -u origin main
```

Abra o endereço do repositório no navegador e confira se as sete pastas e o `README.md` aparecem na página.

## Ciclo de cada entrega

Cada entrega segue os mesmos cinco passos. A página [Entregas por aula](incrementos.md) lista os artefatos de cada entrega e as mensagens de commit esperadas.

1. Atualize a cópia local antes de começar, principalmente se você trabalha em mais de um computador.

```bash
git pull
```

2. Escreva um artefato da entrega e grave um commit só com ele. O exemplo abaixo grava o arquivo de cenários de qualidade da entrega 1.

```bash
git add entrega-1-estilos/cenarios-de-qualidade.md
git commit -m "docs(entrega-1): cenários de qualidade"
```

3. Repita o passo anterior para cada artefato, para o ADR e para a POC. A POC pode ter vários commits, desde que o último deixe a POC executável com os comandos do README dela.

4. Atualize a tabela do `README.md` da raiz e o índice `adr/README.md`. Grave esse ajuste em um commit próprio e envie tudo ao GitHub.

```bash
git add README.md adr/README.md
git commit -m "docs: índice atualizado com a entrega 1"
git push
```

5. Marque a entrega concluída com uma tag anotada e envie a tag ao GitHub.

```bash
git tag -a entrega-1 -m "Entrega 1 · Estilos arquiteturais"
git push origin entrega-1
```

## Convenção das mensagens de commit

As mensagens seguem o formato `tipo(escopo): descrição`, com a descrição em português e no máximo 72 caracteres. A tabela abaixo mostra os tipos usados no projeto.

| Tipo | Uso no projeto |
| --- | --- |
| `docs` | Artefato em Markdown, diagrama Mermaid ou ADR |
| `feat` | Código novo da POC ou contrato OpenAPI e AsyncAPI |
| `test` | Teste automatizado da POC ou arquivo `evidencia.md` |
| `fix` | Correção de um artefato ou da POC já gravados |
| `chore` | Estrutura do repositório, `.gitignore` e configuração |

O escopo é a entrega afetada, como `entrega-3`, ou `adr` quando o commit grava um registro de decisão.

## Revisão de uma decisão anterior

Quando uma entrega nova muda uma decisão já registrada, o ADR antigo continua no repositório. Crie um ADR novo com a decisão revista e altere o estado do ADR antigo para "substituída por ADR-00N". Os dois arquivos entram no mesmo commit para que o histórico mostre a troca.

```bash
git add adr/ADR-003-fronteiras-e-coordenacao.md adr/ADR-007-fronteira-do-estoque.md
git commit -m "docs(adr): ADR-007 substitui ADR-003 na fronteira do estoque"
```

## Conferência antes do envio

Os comandos abaixo mostram o histórico e as tags que serão avaliados. A lista de tags precisa conter as tags `entrega-1` a `entrega-6` e a tag `entrega-final`.

```bash
git log --oneline
git tag --list
git status
```

O `git status` deve informar que não há nada a gravar e que a cópia local está igual à do GitHub. Abra o repositório em uma janela anônima do navegador para confirmar que ele é público. Depois dessa conferência, a tag `entrega-final` é criada no último commit com os comandos abaixo.

```bash
git tag -a entrega-final -m "Projeto integrador concluído"
git push origin entrega-final
```

Envie o endereço do repositório na atividade da disciplina no ambiente virtual, no formato `https://github.com/SEU-USUARIO/loja-aurora-arquitetura`.

## Problemas comuns

| Mensagem ou situação | Solução |
| --- | --- |
| `rejected` ou `fetch first` no `git push` | Execute `git pull --rebase` e repita o `git push` |
| `Permission denied` ou pedido de senha no `git push` | Execute `gh auth login` de novo ou entre na conta do GitHub pelo VS Code |
| Arquivo `.env` ou segredo gravado por engano | Troque o segredo no serviço de origem e remova o arquivo com `git rm --cached .env` antes do próximo commit |
| Tag criada no commit errado | Apague com `git tag -d entrega-N` e `git push origin --delete entrega-N` e crie a tag de novo |
| Pasta da entrega não aparece no GitHub | Confira se a pasta tem pelo menos um arquivo, porque o Git não guarda pastas vazias |
