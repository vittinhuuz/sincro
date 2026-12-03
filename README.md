Sincro

Organize seu dia, ganhe tempo.

O Sincro é um site que ajuda a montar uma rotina diária mais saudável. Eu parti de um problema simples: muita gente sente que o dia não rende e acaba cortando sono, refeição e água para caber tudo. A ideia aqui é você montar a sua rotina e o site avisar quando alguma coisa foge do recomendado.

![Tela da rotina](docs/img/05-rotina.png)

Acesse o Sincro

O site está hospedado na internet e pode ser acessado diretamente pelo navegador, tanto no computador quanto no celular.

Endereço: https://sincro-a16p.onrender.com/



O que ele faz

Você cria uma conta e monta a rotina de duas formas. Na manual, escolhe as atividades e os horários, ou começa de um modelo pronto e ajusta. Na com IA, escreve como é o seu dia hoje e o que quer melhorar, e uma IA monta uma proposta.

Nos dois casos, o Sincro confere a rotina e mostra avisos. Ele olha as horas de sono para a sua idade, atividades no mesmo horário, intervalos muito longos sem comer, poucos lembretes de água e treino perto da hora de dormir. Se está tudo certo, aparece "Rotina equilibrada".

Dá para abrir, editar, imprimir e apagar as rotinas salvas. O site funciona no celular.

| Início | Modelos prontos | Painel |
|---|---|---|
| ![Início](docs/img/01-inicio.png) | ![Modelos](docs/img/04-rotina-manual-modelos.png) | ![Painel](docs/img/06-painel.png) |

Como foi feito

O back-end é em Python com Flask, e o banco de dados é PostgreSQL, hospedado no Neon. O front-end é HTML, CSS e JavaScript puro, servido pelo próprio Flask, então é tudo um projeto só.

O site fica hospedado no Render, que executa a aplicação e disponibiliza o Sincro na internet. O Neon armazena os dados dos usuários e suas rotinas. A Brevo é utilizada para enviar os e-mails de recuperação de senha.

O login usa senha com hash e token JWT. Cada pessoa só consegue acessar as próprias rotinas. O sistema também possui proteção contra tentativas repetidas de login.

A recuperação de senha funciona de duas formas: por código e por e-mail. Na recuperação por e-mail, o Sincro utiliza a Brevo para enviar um link de redefinição. Esse link tem validade de 30 minutos e só pode ser utilizado uma vez.

A IA é o Google Gemini, no plano gratuito. O site manda o perfil, a rotina atual e as regras de saúde, e pede a resposta em JSON. Antes de salvar, eu valido tudo: atividades permitidas, horários no formato certo e um mínimo de itens. Se a IA falhar por qualquer motivo (sem chave, sem internet, cota esgotada), o site monta a rotina por regras e avisa na tela que usou o modo automático. Assim ele não quebra por causa da IA.

As regras de saúde estão no arquivo routine_rules.py. O sono segue faixas por idade e a meta de água utiliza uma referência aproximada por peso. São orientações gerais e não substituem um profissional de saúde.

Hospedagem e serviços

O Sincro utiliza três serviços principais:

Render: hospeda a aplicação e mantém o site disponível pelo endereço público.

Neon: fornece o banco de dados PostgreSQL utilizado para guardar as informações dos usuários e suas rotinas.

Brevo: realiza o envio dos e-mails com links de recuperação de senha.

O código-fonte fica no GitHub. Quando uma atualização é enviada para a branch conectada ao Render, uma nova publicação pode ser iniciada automaticamente.

Inteligência artificial

A integração com inteligência artificial utiliza o Google Gemini. A chave de acesso é configurada no ambiente do servidor e não fica exposta no navegador.

Se a IA estiver indisponível, o Sincro utiliza um modo automático baseado nas regras do próprio sistema. Dessa forma, a criação de rotinas continua disponível mesmo quando a IA não consegue responder.

O plano gratuito do Gemini possui limites de utilização. Para controlar o consumo, o projeto utiliza um limite de gerações por usuário por hora.

Recuperação de senha

O usuário pode recuperar o acesso à conta de duas maneiras:

Por código: utilizando o código de recuperação disponibilizado pelo sistema.

Por e-mail: solicitando um link de redefinição enviado ao endereço cadastrado.

O envio dos links é realizado pela Brevo. Os tokens de recuperação são armazenados de forma protegida e possuem validade de 30 minutos.

Arquivos

app.py             rotas da API, login e validações
ai_service.py      integração com o Gemini
routine_rules.py   regras de saúde, modelos e modo automático
database.py        conexão com o banco de dados
schema_pg.sql      estrutura do banco PostgreSQL
email_service.py   envio de e-mails pela Brevo
requirements.txt   dependências do projeto
Procfile           configuração de inicialização
test_api.py        testes da API
static/            site (HTML, CSS, JavaScript e imagens)
docs/              documentação mais detalhada

A documentação completa, com informações sobre banco de dados, rotas da API, segurança e funcionamento dos serviços, está em docs/DOCUMENTACAO.md.

O guia de configuração da hospedagem, do banco de dados e do envio de e-mails está em docs/GUIA-PASSO-A-PASSO.md.

Privacidade e limitações

O texto que a pessoa escreve na tela da IA é enviado ao Google. No plano gratuito do Gemini, o Google pode utilizar esse conteúdo para melhorar seus produtos. Por isso, o site orienta a não inserir dados sensíveis.

O funcionamento da inteligência artificial depende da disponibilidade e dos limites do serviço do Google Gemini. Quando a IA não consegue gerar uma rotina, o sistema utiliza o modo automático.

O Sincro utiliza serviços separados para hospedagem, armazenamento e envio de e-mails. Isso permite manter o site publicado no Render, os dados armazenados no Neon e a recuperação de senha integrada à Brevo.
