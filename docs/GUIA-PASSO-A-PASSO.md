# Guia de configuração e hospedagem do Sincro

Este guia explica como os serviços utilizados pelo Sincro estão organizados e como configurar a hospedagem, o banco de dados e o envio de e-mails.

O Sincro já está publicado na internet. O usuário não precisa instalar Python, baixar o projeto ou executar comandos para acessar o site.

## 1. Acessar o Sincro

O site está disponível no endereço:

https://sincro-a16p.onrender.com/

Para utilizar:

1. Abra o endereço pelo navegador.
2. Crie uma conta ou entre com uma conta existente.
3. Utilize as funcionalidades disponíveis no site.

O acesso funciona pelo computador e pelo celular.

## 2. Serviços utilizados

O funcionamento do projeto depende principalmente de três serviços.

| Serviço | Responsabilidade |
|---|---|
| Render | Hospedagem da aplicação e disponibilização do site |
| Neon | Banco de dados PostgreSQL |
| Brevo | Envio dos e-mails de recuperação de senha |

O código-fonte fica no GitHub, que também é utilizado para enviar atualizações ao Render.

## 3. Configurar o banco de dados — Neon

O Neon fornece o PostgreSQL utilizado para armazenar os dados do Sincro.

### Configuração

1. Acesse https://neon.tech/.
2. Entre na sua conta ou crie uma.
3. Crie um projeto PostgreSQL.
4. Acesse as informações de conexão do projeto.
5. Copie a connection string disponibilizada pelo Neon.
6. Guarde o endereço para configurar no Render.

A connection string deve ser configurada na variável:

`DATABASE_URL`

**Importante:** essa informação contém credenciais de acesso ao banco. Não publique a connection string no GitHub nem compartilhe com outras pessoas.

## 4. Configurar o envio de e-mails — Brevo

A Brevo é responsável pelo envio dos links de recuperação de senha.

### Configuração

1. Acesse https://www.brevo.com/.
2. Crie uma conta ou entre na conta existente.
3. Configure um endereço de e-mail para utilizar como remetente.
4. Realize a verificação solicitada pela plataforma.
5. Acesse a área de chaves da API.
6. Gere uma chave de API.
7. Copie a chave e guarde em local seguro.

As variáveis utilizadas são:

| Variável | Valor |
|---|---|
| `BREVO_API_KEY` | Chave gerada na Brevo |
| `EMAIL_REMETENTE` | Endereço verificado |
| `EMAIL_NOME` | Nome que aparecerá como remetente |

A chave da API deve ficar somente nas configurações do servidor.

## 5. Configurar a hospedagem — Render

O Render hospeda a aplicação Flask e disponibiliza o site na internet.

### Configuração do serviço

1. Acesse https://render.com/.
2. Entre na conta conectada ao GitHub.
3. Abra o serviço do Sincro.
4. Confira se o repositório correto está conectado.
5. Verifique se a branch de publicação está configurada corretamente.

Os comandos de publicação utilizados pelo projeto são:

**Build Command:**

```bash
pip install -r requirements.txt
```

**Start Command:**

```bash
gunicorn app:app
```

O Render utiliza esses comandos para instalar as dependências e iniciar a aplicação.

## 6. Configurar as variáveis de ambiente no Render

As variáveis de ambiente são necessárias para conectar os serviços externos e proteger as credenciais.

No painel do Render:

1. Abra o serviço do Sincro.
2. Entre em **Environment**.
3. Adicione as variáveis necessárias.
4. Salve as configurações.

| Nome | Valor |
|---|---|
| `SECRET_KEY` | Chave aleatória longa |
| `DATABASE_URL` | Connection string do Neon |
| `BREVO_API_KEY` | Chave da API da Brevo |
| `EMAIL_REMETENTE` | E-mail verificado na Brevo |
| `EMAIL_NOME` | Nome do remetente |
| `APP_URL` | `https://sincro-a16p.onrender.com` |
| `GEMINI_API_KEY` | Chave do Google Gemini |
| `GEMINI_MODEL` | Modelo preferencial, se configurado |
| `IA_LIMITE_HORA` | Limite de gerações de IA por hora |

### Cuidados com as variáveis

- `DATABASE_URL` deve receber o endereço do Neon.
- `APP_URL` deve receber o endereço público do Sincro.
- `BREVO_API_KEY` deve receber a chave criada na Brevo.
- `EMAIL_REMETENTE` precisa corresponder ao endereço verificado.
- `SECRET_KEY` deve ser uma chave aleatória e permanecer estável entre as publicações.
- As credenciais reais nunca devem ser colocadas no código público.

## 7. Como funciona a recuperação por e-mail

Quando o usuário solicita a recuperação de senha:

1. O site envia o e-mail informado para o back-end.
2. O back-end gera um token de recuperação.
3. O token é armazenado de forma protegida no Neon.
4. O sistema cria um link utilizando `APP_URL`.
5. A Brevo envia a mensagem ao usuário.
6. O usuário abre o link recebido.
7. O sistema valida o token e permite cadastrar uma nova senha.

O link expira em 30 minutos e só pode ser utilizado uma vez.

O envio depende da configuração correta da chave da Brevo e do endereço remetente verificado.

## 8. Como funciona a recuperação por código

Além da recuperação por e-mail, o Sincro mantém a opção de recuperação por código.

O código é disponibilizado durante o cadastro e pode ser utilizado para redefinir a senha.

O sistema também permite renovar o código pela área da conta, conforme as funcionalidades disponíveis.

As duas opções permanecem disponíveis no projeto.

## 9. Como funciona a inteligência artificial

O Sincro utiliza o Google Gemini para sugerir rotinas.

A chave é configurada pela variável `GEMINI_API_KEY`.

Quando o usuário solicita uma rotina com IA:

1. O sistema recebe as informações fornecidas.
2. O back-end prepara a solicitação.
3. O Gemini gera uma proposta.
4. O sistema valida os horários e as atividades.
5. A rotina é salva se estiver válida.

Se a IA estiver indisponível, o sistema pode gerar uma rotina pelo modo automático, utilizando as regras internas do projeto.

## 10. Como atualizar o site

O projeto utiliza o GitHub para armazenar o código e o Render para publicar as atualizações.

O processo é:

1. Realizar as alterações nos arquivos do projeto.
2. Enviar as alterações para o repositório GitHub.
3. Aguardar o Render iniciar uma nova publicação.
4. Conferir os eventos e os logs do serviço.
5. Acessar o site e verificar se a atualização foi concluída.

Quando o deploy automático está habilitado, o Render inicia a publicação após receber um novo commit na branch conectada.

O banco de dados do Neon permanece separado dos arquivos da aplicação.

## 11. Verificar se os serviços estão funcionando

### Render

No painel do Render, confira:

- Se o serviço está com status **Live**.
- Se a última publicação foi concluída.
- Se existem erros nos logs.
- Se as variáveis de ambiente estão configuradas.

### Neon

No painel do Neon, confira:

- Se o projeto PostgreSQL está ativo.
- Se a conexão está disponível.
- Se a connection string utilizada no Render está correta.

### Brevo

Na conta da Brevo, confira:

- Se a chave da API está válida.
- Se o remetente está verificado.
- Se as solicitações de envio estão sendo processadas.

### Google Gemini

A funcionalidade de diagnóstico da IA no próprio Sincro pode ser utilizada para verificar a conexão e identificar problemas de configuração.

## 12. Problemas comuns

| Problema | O que verificar |
|---|---|
| O site não abre | Status do serviço e logs do Render |
| O site apresenta erro interno | Logs da aplicação e variáveis de ambiente |
| O login não funciona | Conexão com Neon e configuração de `SECRET_KEY` |
| As rotinas não são salvas | Conexão com PostgreSQL e erros da API |
| O e-mail de recuperação não chega | Chave da Brevo e remetente verificado |
| O link de recuperação está incorreto | Valor de `APP_URL` |
| A IA não gera uma rotina | Chave, disponibilidade e limite do Gemini |
| A atualização não aparece | Status do deploy e branch conectada |
| O site demora para abrir | Verifique o estado do serviço no Render e os registros de inicialização |

## 13. Checklist de configuração

- [ ] Repositório do Sincro conectado ao Render.
- [ ] Serviço do Render configurado.
- [ ] Build Command configurado.
- [ ] Start Command configurado.
- [ ] Projeto PostgreSQL criado no Neon.
- [ ] `DATABASE_URL` configurada.
- [ ] Conta Brevo configurada.
- [ ] Remetente verificado na Brevo.
- [ ] `BREVO_API_KEY` configurada.
- [ ] `EMAIL_REMETENTE` configurada.
- [ ] `APP_URL` configurada.
- [ ] `SECRET_KEY` configurada.
- [ ] Chave do Gemini configurada, caso a IA seja utilizada.
- [ ] Site publicado e acessível pelo endereço público.
- [ ] Cadastro e login testados.
- [ ] Criação e salvamento de rotinas testados.
- [ ] Recuperação por código testada.
- [ ] Recuperação por e-mail testada.
- [ ] Funcionalidade de IA testada.

## 14. Endereço oficial

O Sincro pode ser acessado diretamente pelo seguinte endereço:

https://sincro-a16p.onrender.com/

O usuário não precisa realizar nenhuma configuração técnica para utilizar o site. As configurações descritas neste documento são destinadas à manutenção e administração do projeto.
