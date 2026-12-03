
// Cliente da API do Sincro.
const Sincro = (() => {
  const BASE = "/api";

  async function chamar(metodo, caminho, corpo, sinal) {
    const headers = { "Content-Type": "application/json" };
    const token = localStorage.getItem("sincro_token");

    if (token) {
      headers["Authorization"] = "Bearer " + token;
    }

    const resp = await fetch(BASE + caminho, {
      method: metodo,
      headers,
      body: corpo ? JSON.stringify(corpo) : undefined,
      signal: sinal,
    }).catch(e => {
      const x = new Error(
        e.name === "AbortError"
          ? "A geração foi cancelada ou demorou demais. Tente de novo."
          : "Sem conexão com o servidor. Verifique a internet e tente de novo."
      );

      x.status = e.name === "AbortError" ? -1 : 0;
      throw x;
    });

    const dados = await resp.json().catch(() => ({}));

    if (!resp.ok) {
      const erro = new Error(dados.erro || "Erro inesperado.");
      erro.status = resp.status;

      if (resp.status === 401 && token) {
        localStorage.removeItem("sincro_token");
        window.dispatchEvent(new Event("sincro:sessao-expirada"));
      }

      throw erro;
    }

    return dados;
  }

  return {
    estaLogado: () => !!localStorage.getItem("sincro_token"),

    sair: () => localStorage.removeItem("sincro_token"),

    // CADASTRO CORRIGIDO
    async cadastrar({
      nome,
      sobrenome,
      data_nascimento,
      email,
      senha,
      confirmar_senha
    }) {
      const d = await chamar("POST", "/auth/cadastro", {
        nome,
        sobrenome,
        data_nascimento,
        email,
        senha,
        confirmar_senha
      });

      localStorage.setItem("sincro_token", d.token);

      return {
        ...d.usuario,
        codigo_recuperacao: d.codigo_recuperacao
      };
    },
 solicitarRecuperacao: email =>
      chamar("POST", "/auth/esqueci", { email }),

    redefinirSenha: (token, nova_senha, confirmar_senha) =>
      chamar("POST", "/auth/redefinir", {
        token,
        nova_senha,
        confirmar_senha
      }),
      
    async recuperarSenha({
      email,
      codigo,
      nova_senha,
      confirmar_senha
    }) {
      const d = await chamar("POST", "/auth/recuperar", {
        email,
        codigo,
        nova_senha,
        confirmar_senha
      });

      localStorage.setItem("sincro_token", d.token);

      return {
        ...d.usuario,
        codigo_recuperacao: d.codigo_recuperacao
      };
    },

    novoCodigo: senha =>
      chamar("POST", "/auth/novo-codigo", { senha }),

    modelos: () =>
      chamar("GET", "/modelos"),

    diagnosticoIA: () =>
      chamar("GET", "/ia/diagnostico"),

    async entrar(email, senha) {
      const d = await chamar("POST", "/auth/login", {
        email,
        senha
      });

      localStorage.setItem("sincro_token", d.token);
      return d.usuario;
    },

    perfil: () =>
      chamar("GET", "/auth/me"),

    async alterarSenha(senha_atual, nova_senha, confirmar_senha) {
      const d = await chamar("POST", "/auth/alterar-senha", {
        senha_atual,
        nova_senha,
        confirmar_senha
      });

      localStorage.setItem("sincro_token", d.token);
      return d;
    },

    async excluirConta(senha) {
      const d = await chamar("DELETE", "/auth/conta", { senha });
      localStorage.removeItem("sincro_token");
      return d;
    },

    recomendacoes: () =>
      chamar("GET", "/atividades"),

    criarRotinaManual: (titulo, itens) =>
      chamar("POST", "/rotinas/manual", { titulo, itens }),

    criarRotinaComIA: (dados, sinal) =>
      chamar("POST", "/rotinas/ia", dados, sinal),

    listarRotinas: () =>
      chamar("GET", "/rotinas"),

    verRotina: id =>
      chamar("GET", `/rotinas/${id}`),

    editarRotina: (id, titulo, itens) =>
      chamar("PUT", `/rotinas/${id}`, { titulo, itens }),

    apagarRotina: id =>
      chamar("DELETE", `/rotinas/${id}`),
  };
})();
