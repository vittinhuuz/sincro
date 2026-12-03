# Documentação técnica do Sincro

Este documento apresenta o funcionamento do Sincro, sua arquitetura, tecnologias utilizadas, banco de dados, integrações e recursos de segurança.

O Sincro é uma aplicação web publicada na internet. O acesso dos usuários é feito diretamente pelo endereço público:

https://sincro-a16p.onrender.com/

Não é necessário instalar ou executar o projeto no computador para utilizar o site.

## Sumário

1. Visão geral
2. Funcionalidades
3. Tecnologias utilizadas
4. Arquitetura do sistema
5. Estrutura dos arquivos
6. Banco de dados — Neon
7. Hospedagem — Render
8. Envio de e-mails — Brevo
9. Inteligência artificial — Google Gemini
10. Recuperação de senha
11. API e comunicação
12. Front-end
13. Segurança
14. Variáveis de ambiente
15. Testes e manutenção
16. Limitações e melhorias futuras

---

## 1. Visão geral

O Sincro foi desenvolvido para ajudar as pessoas a organizar suas atividades diárias e construir uma rotina mais equilibrada.

O problema identificado é que muitas pessoas têm dificuldade para distribuir o tempo entre sono, alimentação, hidratação, trabalho, estudos, exercícios e lazer.

A solução é permitir que o usuário monte uma rotina e receba avisos quando algum horário ou atividade não estiver de acordo com as recomendações utilizadas pelo sistema.

O projeto está disponível pela internet e pode ser acessado em computadores e celulares.

**Endereço público:** https://sincro-a16p.onrender.com/

## 2. Funcionalidades

O sistema oferece:

- Cadastro de usuários.
- Login e autenticação.
- Criação manual de rotinas.
- Modelos prontos de rotina.
- Criação de rotinas com inteligência artificial.
- Geração automática de rotina quando a IA não está disponível.
- Análise de horários e recomendações.
- Visualização, edição e exclusão de rotinas.
- Recuperação de senha por código.
- Recuperação de senha por e-mail.
- Gerenciamento da conta do usuário.

## 3. Tecnologias utilizadas

| Tecnologia | Utilização |
|---|---|
| Python | Linguagem do back-end |
| Flask | Framework responsável pela aplicação e API |
| HTML | Estrutura das páginas |
| CSS | Aparência e adaptação para dispositivos |
| JavaScript | Interações e comunicação com a API |
| PostgreSQL | Banco de dados |
| Neon | Hospedagem do banco PostgreSQL |
| Render | Hospedagem da aplicação web |
| Brevo | Envio de e-mails |
| Google Gemini | Inteligência artificial |
| GitHub | Armazenamento e controle do código |

## 4. Arquitetura do sistema

O Sincro utiliza serviços separados para executar suas principais funções.

```text
             USUÁRIO
                |
                v
       SITE PUBLICADO NO RENDER
                |
                v
          APLICAÇÃO FLASK
           /     |      \
          /      |       \
         v       v        v
      NEON     BREVO    GEMINI
    PostgreSQL  E-mail     IA
```

### Funcionamento

1. O usuário acessa o endereço público do Sincro.
2. O Render disponibiliza a aplicação Flask.
3. O Flask recebe as solicitações feitas pelo site.
4. O Neon armazena os dados dos usuários e suas rotinas.
5. A Brevo realiza o envio dos e-mails de recuperação de senha.
6. O Google Gemini é utilizado para gerar sugestões de rotinas.

O código-fonte fica armazenado no GitHub. O Render utiliza o repositório conectado para receber e publicar atualizações.

## 5. Estrutura dos arquivos

| Arquivo ou pasta | Função |
|---|---|
| `app.py` | Aplicação Flask, rotas, autenticação e validações |
| `database.py` | Conexão e operações com o banco de dados |
| `schema_pg.sql` | Estrutura das tabelas PostgreSQL |
| `email_service.py` | Integração de envio de e-mails pela Brevo |
| `ai_service.py` | Integração com o Google Gemini |
| `routine_rules.py` | Regras, recomendações e modelos de rotinas |
| `requirements.txt` | Bibliotecas necessárias para a aplicação |
| `Procfile` | Configuração de inicialização |
| `test_api.py` | Testes da API |
| `static/index.html` | Página principal |
| `static/js/app.js` | Telas, navegação e interações |
| `static/js/sincro-api.js` | Comunicação entre o front-end e a API |
| `static/css/style.css` | Estilos do site |
| `static/img/` | Imagens e logotipos |
| `docs/` | Documentação do projeto |

## 6. Banco de dados — Neon

O Neon fornece o banco de dados PostgreSQL utilizado pelo Sincro.

Ele é responsável por armazenar as informações necessárias ao funcionamento do sistema, como:

- Dados dos usuários.
- Informações de autenticação.
- Rotinas cadastradas.
- Atividades e horários.
- Informações relacionadas à recuperação de senha.

A conexão é feita pelo back-end por meio da variável de ambiente `DATABASE_URL`.

A aplicação não depende de um arquivo de banco de dados armazenado junto aos arquivos do site. Os dados ficam no serviço PostgreSQL do Neon.

Isso permite que uma nova publicação do site no Render não dependa dos arquivos temporários da hospedagem para manter as informações do banco.

## 7. Hospedagem — Render

O Render é responsável por hospedar e executar a aplicação Flask.

O endereço público do projeto é:

https://sincro-a16p.onrender.com/

A aplicação é conectada ao repositório do GitHub. Quando uma atualização é enviada para a branch configurada, o Render pode iniciar automaticamente um novo processo de publicação.

### Configuração de publicação

**Build Command:**

```bash
pip install -r requirements.txt
```

**Start Command:**

```bash
gunicorn app:app
```

As variáveis de ambiente são configuradas no painel do Render, na seção **Environment**.

O Render executa a aplicação, enquanto o Neon mantém o banco de dados separado.

### Atualizações

O processo de atualização é:

1. Alterar os arquivos do projeto.
2. Enviar as alterações para o GitHub.
3. Aguardar o Render iniciar a publicação.
4. Conferir os logs e o status do serviço.
5. Acessar o site para verificar o funcionamento.

Uma publicação concluída não substitui os dados armazenados no Neon.

## 8. Envio de e-mails — Brevo

A Brevo é utilizada para enviar mensagens de recuperação de senha.

A integração está organizada no arquivo `email_service.py`.

O back-end utiliza a API da Brevo para solicitar o envio de mensagens ao endereço informado pelo usuário.

### Configurações necessárias

| Variável | Função |
|---|---|
| `BREVO_API_KEY` | Chave de acesso à API da Brevo |
| `EMAIL_REMETENTE` | Endereço de e-mail verificado na Brevo |
| `EMAIL_NOME` | Nome exibido como remetente |

O endereço remetente precisa estar verificado na conta Brevo.

A chave da API fica configurada no ambiente do servidor e não deve ser colocada no código do front-end ou publicada no GitHub.

## 9. Inteligência artificial — Google Gemini

O Sincro utiliza o Google Gemini para sugerir rotinas a partir das informações fornecidas pelo usuário.

A integração está no arquivo `ai_service.py`.

O sistema envia informações necessárias para a geração da rotina e solicita uma resposta estruturada. Antes de salvar os dados, o back-end verifica se a resposta atende às regras esperadas.

### Funcionamento

1. O usuário informa como é sua rotina atual.
2. O usuário descreve o que deseja melhorar.
3. O back-end prepara a solicitação para a IA.
4. O Gemini retorna uma sugestão.
5. O sistema valida as atividades e os horários.
6. A rotina é salva se estiver dentro das regras aceitas.

### Modo automático

Se a IA estiver indisponível, sem chave configurada, sem conexão ou com a cota esgotada, o sistema pode utilizar as regras internas para gerar uma rotina alternativa.

Essa função evita que a criação de rotinas dependa exclusivamente da disponibilidade do Gemini.

A variável `GEMINI_API_KEY` é configurada no ambiente do servidor.

### Limite de utilização

O projeto possui um limite de gerações por usuário por hora, configurável pela variável `IA_LIMITE_HORA`.

### Privacidade

As informações inseridas pelo usuário na funcionalidade de IA são enviadas ao Google para processamento. O usuário deve evitar inserir dados sensíveis.

## 10. Recuperação de senha

O Sincro oferece duas formas de recuperação de senha.

### 10.1 Recuperação por código

O usuário recebe um código de recuperação durante o cadastro. Esse código pode ser utilizado para definir uma nova senha caso perca o acesso à conta.

O código é armazenado de forma protegida no banco de dados e pode ser renovado pela área da conta, conforme as funcionalidades disponíveis no sistema.

### 10.2 Recuperação por e-mail

O usuário informa o e-mail cadastrado na tela de recuperação.

O processo funciona da seguinte forma:

1. O sistema recebe o endereço informado.
2. O back-end gera um token aleatório.
3. O hash do token é armazenado no banco.
4. O sistema cria um link de redefinição usando a variável `APP_URL`.
5. A Brevo recebe a solicitação de envio do e-mail.
6. O usuário abre o link e cadastra uma nova senha.
7. O servidor valida o token e atualiza a senha.

O link possui validade de 30 minutos e pode ser utilizado apenas uma vez.

A resposta da solicitação é genérica para evitar revelar se determinado endereço de e-mail possui cadastro.

### Rotas relacionadas

- `POST /api/auth/esqueci`
- `POST /api/auth/redefinir`

## 11. API e comunicação

O front-end se comunica com o back-end por meio de solicitações HTTP e respostas em JSON.

A aplicação utiliza rotas organizadas sob o caminho `/api`.

Entre as funções disponíveis estão:

- Cadastro e autenticação.
- Consulta dos dados do usuário.
- Recuperação e alteração de senha.
- Consulta de atividades e modelos.
- Criação de rotinas manuais.
- Criação de rotinas com IA.
- Listagem, consulta, edição e exclusão de rotinas.
- Diagnóstico da integração com a IA.
- Verificação de saúde da aplicação.

As rotas protegidas exigem autenticação por token JWT enviado no cabeçalho `Authorization`.

## 12. Front-end

O front-end utiliza HTML, CSS e JavaScript, sem depender de um framework de interface.

A aplicação funciona como uma página única, com navegação interna controlada pelo JavaScript.

O arquivo `static/js/app.js` organiza as telas e a navegação.

O arquivo `static/js/sincro-api.js` concentra a comunicação com as rotas do back-end.

O arquivo `static/css/style.css` controla a aparência, os componentes e a adaptação para diferentes tamanhos de tela.

O site pode ser acessado pelo navegador no computador ou no celular.

## 13. Segurança

O projeto utiliza mecanismos para proteger as contas e os dados dos usuários.

Entre eles:

- Senhas armazenadas em formato de hash.
- Autenticação por token JWT.
- Validação dos dados recebidos pela API.
- Controle de acesso às rotinas de cada usuário.
- Proteção contra tentativas repetidas de login.
- Tokens de recuperação armazenados por hash.
- Tokens de redefinição com validade limitada e uso único.
- Chaves de API armazenadas em variáveis de ambiente.
- Consultas ao banco de dados com parâmetros.
- Tratamento de erros no back-end.

As chaves e credenciais não devem ser compartilhadas nem publicadas no repositório.

## 14. Variáveis de ambiente

As configurações sensíveis são fornecidas ao servidor por variáveis de ambiente.

| Variável | Descrição |
|---|---|
| `SECRET_KEY` | Chave utilizada para proteger os tokens |
| `DATABASE_URL` | Endereço de conexão com o PostgreSQL do Neon |
| `BREVO_API_KEY` | Chave da API da Brevo |
| `EMAIL_REMETENTE` | Endereço verificado para envio de e-mails |
| `EMAIL_NOME` | Nome do remetente |
| `APP_URL` | Endereço público do Sincro |
| `GEMINI_API_KEY` | Chave da API do Google Gemini |
| `GEMINI_MODEL` | Modelo de IA preferencial |
| `IA_LIMITE_HORA` | Limite de gerações de IA por usuário por hora |

As variáveis utilizadas em produção devem ser configuradas no painel do Render, em **Environment**.

O arquivo `.env.example` serve apenas como modelo de configuração. Credenciais reais não devem ser inseridas nele.

## 15. Testes e manutenção

O projeto possui o arquivo `test_api.py`, destinado a verificar o funcionamento de partes da API.

Os testes podem abranger funcionalidades como:

- Cadastro e validação de usuários.
- Login e autenticação.
- Recuperação de senha.
- Criação e edição de rotinas.
- Modelos prontos.
- Regras de validação.
- Integração com inteligência artificial.
- Modo automático quando a IA falha.

A manutenção da versão publicada envolve acompanhar os logs do Render, verificar a conexão com o Neon e conferir o envio de e-mails pela Brevo.

O usuário final não precisa executar esses testes para acessar o site.

## 16. Limitações e melhorias futuras

A disponibilidade de algumas funcionalidades depende de serviços externos.

- A geração com IA depende da disponibilidade e dos limites do Google Gemini.
- O envio de e-mails depende da configuração e disponibilidade da Brevo.
- O acesso ao banco depende da conexão com o Neon.
- A disponibilidade do site depende do serviço de hospedagem Render.

Possíveis melhorias futuras incluem notificações, exportação de rotinas, histórico de alterações e novos modelos de organização.

## Considerações finais

O Sincro reúne ferramentas de organização pessoal em um site acessível pela internet.

O Render é responsável pela hospedagem, o Neon pelo armazenamento dos dados, a Brevo pelo envio de e-mails e o Google Gemini pela geração de sugestões com inteligência artificial.

Essa estrutura separa as responsabilidades dos serviços e facilita a manutenção e a evolução do projeto.
