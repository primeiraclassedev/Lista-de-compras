import Link from "next/link";

/** Logo horizontal; troca claro/escuro conforme o tema do sistema. */
export default function Logo({ altura = 40 }: { altura?: number }) {
  return (
    <Link href="/" aria-label="Lista Feita — início" style={{ display: "inline-flex" }}>
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img className="logo-claro" src="/logo.svg" alt="Lista Feita" height={altura} />
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img className="logo-escuro" src="/logo-dark.svg" alt="" aria-hidden height={altura} />
    </Link>
  );
}
