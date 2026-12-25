"use client";

/**
 * Botão "Entrar com Google" via Google Identity Services.
 * Requer NEXT_PUBLIC_GOOGLE_CLIENT_ID (o mesmo do back-end).
 * Sem a variável, o botão simplesmente não aparece.
 *
 * O script do GSI e o initialize() rodam uma única vez por
 * carregamento de página, mesmo navegando entre /login e /cadastro
 * (sem isso o Google avisa "initialize() is called multiple times").
 * O callback registrado no initialize delega para o handler da
 * instância montada no momento, então o login continua funcionando
 * depois de ir e voltar entre as telas.
 */
import { useEffect, useRef, useState } from "react";
import { loginGoogle } from "@/lib/api";

declare global {
  interface Window {
    google?: {
      accounts: {
        id: {
          initialize: (cfg: { client_id: string; callback: (r: { credential: string }) => void }) => void;
          renderButton: (el: HTMLElement, cfg: Record<string, unknown>) => void;
        };
      };
    };
  }
}

type HandlerCredencial = (credential: string) => Promise<void>;

// Estado compartilhado entre montagens do componente (login/cadastro).
let promessaScript: Promise<void> | null = null;
let clientIdInicializado: string | null = null;
let handlerAtual: HandlerCredencial | null = null;

function carregarScriptGoogle(): Promise<void> {
  if (window.google) return Promise.resolve();
  if (promessaScript) return promessaScript;

  promessaScript = new Promise<void>((resolve, reject) => {
    const existente = document.querySelector<HTMLScriptElement>(
      'script[src="https://accounts.google.com/gsi/client"]'
    );
    const script = existente ?? document.createElement("script");
    script.addEventListener("load", () => resolve(), { once: true });
    script.addEventListener(
      "error",
      () => {
        // Libera para tentar de novo na próxima montagem.
        promessaScript = null;
        reject(new Error("Falha ao carregar o script do Google."));
      },
      { once: true }
    );
    if (!existente) {
      script.src = "https://accounts.google.com/gsi/client";
      script.async = true;
      document.head.appendChild(script);
    }
  });
  return promessaScript;
}

function inicializarUmaVez(clientId: string) {
  if (!window.google || clientIdInicializado === clientId) return;
  // Marca antes de chamar: se outra montagem chegar no mesmo
  // instante, ela enxerga a trava e não inicializa de novo.
  clientIdInicializado = clientId;
  try {
    window.google.accounts.id.initialize({
      client_id: clientId,
      callback: (resposta) => {
        void handlerAtual?.(resposta.credential);
      },
    });
  } catch (e) {
    clientIdInicializado = null;
    throw e;
  }
}

export default function GoogleButton({ onSucesso }: { onSucesso: () => void }) {
  const ref = useRef<HTMLDivElement>(null);
  const onSucessoRef = useRef(onSucesso);
  const [erro, setErro] = useState("");
  const clientId = process.env.NEXT_PUBLIC_GOOGLE_CLIENT_ID;

  useEffect(() => {
    onSucessoRef.current = onSucesso;
  });

  useEffect(() => {
    if (!clientId || !ref.current) return;
    let cancelado = false;

    const handler: HandlerCredencial = async (credential) => {
      setErro("");
      try {
        await loginGoogle(credential);
        onSucessoRef.current();
      } catch (e) {
        setErro(e instanceof Error ? e.message : "Não foi possível entrar com o Google.");
      }
    };
    handlerAtual = handler;

    carregarScriptGoogle()
      .then(() => {
        if (cancelado || !window.google || !ref.current) return;
        inicializarUmaVez(clientId);
        // Limpa antes de desenhar: remontagem (StrictMode/navegação)
        // não duplica o botão dentro do mesmo container.
        ref.current.innerHTML = "";
        window.google.accounts.id.renderButton(ref.current, {
          theme: "outline",
          size: "large",
          width: 320,
          text: "continue_with",
          locale: "pt-BR",
        });
      })
      .catch(() => {
        // Sem script, sem botão — mesmo comportamento de antes.
      });

    return () => {
      cancelado = true;
      if (handlerAtual === handler) handlerAtual = null;
      // O script e o initialize ficam: são reutilizados na
      // próxima montagem em vez de recriados.
    };
  }, [clientId]);

  if (!clientId) return null;
  return (
    <div style={{ marginTop: 20 }}>
      <div ref={ref} style={{ display: "flex", justifyContent: "center" }} />
      {erro && <p className="erro">{erro}</p>}
    </div>
  );
}
