import { useEffect, useState } from "react";
import { lire, propre, type Explication } from "./api";

/** Un message, avec les mots qui font monter la note surlignés. */
export function Mots({ texte }: { texte: string }) {
  const [e, setE] = useState<Explication | null>(null);
  useEffect(() => {
    let actif = true;
    setE(null);
    lire<Explication>("/api/expliquer", { messages: [texte] }).then((r) => actif && setE(r)).catch(() => undefined);
    return () => { actif = false; };
  }, [texte]);
  if (!e) return <>{propre(texte)}</>;
  const fort = Math.max(...e.mots.map((m) => m.effet), 0.0001);
  return (
    <>
      {e.mots.map((m, i) => (
        <span key={i}>{m.effet > fort * 0.35 ? <mark>{propre(m.mot)}</mark> : propre(m.mot)} </span>
      ))}
    </>
  );
}
