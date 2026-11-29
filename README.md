# Livros Vai na Web

Aplicação web para cadastrar livros para doação, consultar livros disponíveis e registrar solicitações. O projeto transforma o site original em uma aplicação Flask com páginas dinâmicas e dados persistidos.

## Aplicação publicada

Acesse a versão publicada no PythonAnywhere: [https://marcellaglvs.pythonanywhere.com](https://marcellaglvs.pythonanywhere.com).

## Tecnologias

- Python e Flask
- Jinja2
- Flask-SQLAlchemy e SQLite
- HTML e CSS
- Bootstrap 5 via CDN

## Executar localmente

Requer Python 3.10 ou superior.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
flask --app app run --debug
```

Abra http://127.0.0.1:5000. O banco SQLite e suas tabelas são criados na primeira inicialização. Para criar as tabelas manualmente, use:

```bash
flask --app app init-db
```

## Configuração

As configurações podem ser definidas no arquivo `.env`:

- `SECRET_KEY`: chave usada pelo Flask para assinar sessões. Troque o valor de desenvolvimento por uma chave aleatória antes de publicar.
- `DATABASE_URL`: URL SQLAlchemy. Por padrão, o SQLite fica em `instance/livros.db`.
- `LOG_LEVEL`: nível de logging da aplicação (`DEBUG`, `INFO`, `WARNING`, `ERROR` ou `CRITICAL`; padrão `INFO`). Os logs registram inicialização, operações relevantes e exceções sem incluir dados de formulário ou credenciais.
- `PORT`: porta do servidor (padrão `5000`).
- `FLASK_DEBUG`: use `true` apenas durante o desenvolvimento.

O arquivo `.env` e o banco local não devem ser enviados ao Git.

## Guia do usuário

- **Início:** veja os livros disponíveis mais recentes e acesse as principais áreas do site.
- **Consultar livros:** abra "Livros doados" para ver os livros disponíveis. Use a busca para pesquisar por título, autor ou categoria.
- **Ver detalhes:** selecione um livro para consultar sua descrição, categoria, disponibilidade e informações de quem o compartilhou.
- **Doar um livro:** acesse "Quero doar", preencha os dados do livro e seus dados de contato e envie o formulário.
- **Solicitar um livro:** abra os detalhes de um livro disponível, selecione "Solicitar este livro" e informe seus dados de contato.
- **Sobre:** consulte informações sobre o objetivo do projeto.

As doações e solicitações ficam salvas no banco SQLite e permanecem disponíveis após reiniciar a aplicação.

## Publicar no PythonAnywhere

1. Envie o projeto para sua conta (por exemplo, clone o repositório em `/home/<usuario>/DEV-WEB---SITE---DOACAO-DE-LIVROS-main`). No painel **Web**, crie uma aplicação Flask usando a versão de Python desejada. Use a mesma versão para criar o ambiente virtual.
2. No console **Bash** do PythonAnywhere, instale as dependências no ambiente virtual:

   ```bash
   cd ~/DEV-WEB---SITE---DOACAO-DE-LIVROS-main
   python3.13 -m venv ~/.virtualenvs/livros
   source ~/.virtualenvs/livros/bin/activate
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

   Se o painel não oferecer Python 3.13, substitua `python3.13` pela versão selecionada para a aplicação.
3. Crie um `.env` na raiz do projeto (não use valores de exemplo) e mantenha-o fora do Git:

   ```bash
   python -c 'import secrets; print(secrets.token_hex(32))'
   ```

   Copie o valor gerado para `SECRET_KEY` no `.env`, junto com as outras configurações. Troque `<usuario>` pelo nome da sua conta:

   ```dotenv
   SECRET_KEY=<valor-aleatorio-gerado>
   DATABASE_URL=sqlite:////home/<usuario>/DEV-WEB---SITE---DOACAO-DE-LIVROS-main/instance/livros.db
   LOG_LEVEL=INFO
   ```

   O diretório `instance` deve ser gravável pela aplicação. O esquema inicial do banco é criado quando a aplicação inicia; faça cópias de segurança do arquivo `instance/livros.db`.
4. No painel **Web**, selecione a mesma versão do Python e informe o caminho do ambiente virtual em **Virtualenv**, por exemplo `/home/<usuario>/.virtualenvs/livros`.
5. Abra o arquivo WSGI indicado no painel. Configure o caminho do projeto e importe a aplicação Flask de `app.py`:

   ```python
   import sys

   project_home = "/home/<usuario>/DEV-WEB---SITE---DOACAO-DE-LIVROS-main"
   if project_home not in sys.path:
       sys.path.insert(0, project_home)

   from app import app as application
   ```

6. Salve o arquivo WSGI e clique em **Reload** na página **Web**. Abra a URL exibida no painel. Se houver erro, consulte **Log files** no painel e confirme os caminhos do projeto, do ambiente virtual e do banco, além da instalação das dependências.

Não habilite modo debug em produção. A configuração `.env` contém a chave secreta e não deve ser publicada nem incluída em capturas de tela ou logs.

## Models e persistência

- `Doador`: nome, e-mail único e telefone de contato.
- `Livro`: título, autor, categoria, descrição, imagem, status e referência ao doador.
- `SolicitacaoDoacao`: livro solicitado, pessoa solicitante, mensagem e status.

Os relacionamentos permitem consultar o doador de um livro e as solicitações associadas.

## Rotas

- `/`: página inicial.
- `/livros`: lista e pesquisa livros disponíveis.
- `/livros/<id>`: detalhes de um livro.
- `/doar`: formulário de cadastro de doação.
- `/livros/<id>/solicitar`: formulário de solicitação de um livro.
- `/sobre`: informações sobre o projeto.

## Organização da aplicação

```text
app.py                 configuração e inicialização da aplicação Flask
wsgi.py                ponto de entrada WSGI alternativo para hospedagem
extensions.py          extensão SQLAlchemy compartilhada
models.py              models Doador, Livro e SolicitacaoDoacao
routes.py              rotas e fluxos de doação e solicitação
templates/             templates Jinja2 das páginas
static/assets/         imagens do site
static/css/styles.css  estilos
tests/                 testes da aplicação
instance/              banco SQLite local, gerado e não versionado
requirements.txt       dependências Python
.env.example           exemplo de configuração por variáveis de ambiente
```

## Testes

Execute os testes com:

```bash
python -m unittest discover -s tests -v
```

## Integrante e tarefa

- Gabrielle Rosa (`n2Gabrielle`): implementação da estrutura Flask, configuração do SQLAlchemy, models `Doador`, `Livro` e `SolicitacaoDoacao`, rotas e persistência de doações e solicitações.

- Tamires dos Santos (`hadesemeupai`): conversão das páginas atuais do site em telas Jinja2 dinâmicas e implementação dos formulários da aplicação.

- Marcella Gonçalves (`marcellaglvs`): logs para debug, README do grupo e preparação/validação da implantação.