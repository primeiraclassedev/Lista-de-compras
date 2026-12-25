"use client";

/**
 * Botão "Entrar com Google" via Google Identity Services.
 * Requer NEXT_PUBLIC_GOOGLE_CLIENT_ID (o mesmo do back-end).
 * Sem a variável, o botão simplesmente não aparece.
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

export default function GoogleButton({ onSucesso }: { onSucesso: () => void }) {
  const ref = useRef<HTMLDivElement>(null);
  const [erro, setErro] = useState("");
  const clientId = process.env.NEXT_PUBLIC_GOOGLE_CLIENT_ID;

  useEffect(() => {
    if (!clientId || !ref.current) return;
    const script = document.createElement("script");
    script.src = "https://accounts.google.com/gsi/client";
    script.async = true;
    script.onload = () => {
      if (!window.google || !ref.current) return;
      window.google.accounts.id.initialize({
        client_id: clientId,
        callback: async (resposta) => {
          try {
            await loginGoogle(resposta.credential);
            onSucesso();
          } catch (e) {
            setErro(e instanceof Error ? e.message : "Não foi possível entrar com o Google.");
          }
        },
      });
      window.google.accounts.id.renderButton(ref.current, {
        theme: "outline",
        size: "large",
        width: 320,
        text: "continue_with",
        locale: "pt-BR",
      });
    };
    document.head.appendChild(script);
    return () => {
      script.remove();
    };
  }, [clientId, onSucesso]);

  if (!clientId) return null;
  return (
    <div style={{ marginTop: 20 }}>
      <div ref={ref} style={{ display: "flex", justifyContent: "center" }} />
      {erro && <p className="erro">{erro}</p>}
    </div>
  );
}
