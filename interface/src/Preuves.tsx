import { useState } from "react";
import { entier, pourcent, propre, useApi, type Evaluation, type Message } from "./api";

function Courbes({ e }: { e: Evaluation }) {
  const [vu, setVu] = useState(10);
  const { courbes, choix } = e.test;
  const [L, H, g, b] = [720, 410, 82, 56];
  const x = (v: number) => g + (v / 100) * (L - g - 14);
  const y = (v: number) => 12 + (1 - v) * (H - b - 12);
  const trace = (c: number[]) => c.map((v, i) => `${i ? "L" : "M"}${x(i)} ${y(v)}`).join("");
  const lire = (ev: React.PointerEvent<SVGSVGElement>) => {
    const r = ev.currentTarget.getBoundingClientRect();
    setVu(Math.max(0, Math.min(100, Math.round(((((ev.clientX - r.left) / r.width) * L - g) / (L - g - 14)) * 100))));
  };
  return (
    <figure className="graphique">
      <div className="cle">
        <span><i className="t-nouveau" />Nouveau modèle</span><span><i className="t-ancien" />Recette de 2023</span><span><i className="t-hasard" />Au hasard</span>
      </div>
      <p aria-live="polite"><strong>En lisant {vu} % des messages :</strong> {pourcent(courbes[choix][vu])} des mécontents, contre {pourcent(courbes.A[vu])} en 2023.</p>
      <svg viewBox={`0 0 ${L} ${H}`} onPointerMove={lire} onPointerDown={lire} role="img" aria-label="Part des mécontents trouvés selon la part des messages lus">
        {[0, 0.25, 0.5, 0.75, 1].map((v) => (
          <g key={v}>
            <line x1={g} x2={L - 14} y1={y(v)} y2={y(v)} className="grille" />
            <text x={g - 8} y={y(v) + 5} textAnchor="end">{v * 100} %</text>
            <text x={x(v * 100)} y={H - b + 20} textAnchor={v === 1 ? "end" : "middle"}>{v * 100} %</text>
          </g>
        ))}
        <line x1={x(vu)} x2={x(vu)} y1={y(1)} y2={y(0)} className="repere" />
        <path d={`M${x(0)} ${y(0)}L${x(100)} ${y(1)}`} className="s-hasard" />
        <path d={trace(courbes.A)} className="s-ancien" />
        <path d={trace(courbes[choix])} className="s-nouveau" />
        <circle cx={x(vu)} cy={y(courbes.A[vu])} r="6" className="p-ancien" />
        <circle cx={x(vu)} cy={y(courbes[choix][vu])} r="6" className="p-nouveau" />
        <text x={(L + g) / 2} y={H - 4} textAnchor="middle">Part des messages lus</text>
      </svg>
    </figure>
  );
}

export function Preuves() {
  const { donnees: e, erreur } = useApi<Evaluation>("/api/evaluation");
  const { donnees: pile } = useApi<Message[]>("/api/pile");
  if (erreur) return <p className="avis">Les résultats ne répondent pas.</p>;
  if (!e) return <p className="avis">Lecture des résultats…</p>;
  const t = e.test;
  const lus = Math.round(t.messages * 0.1);
  const manques = pile?.filter((m) => m.sentiment === 1).sort((a, b) => b.place - a.place).slice(0, 5);
  const alertes = pile?.filter((m) => m.sentiment === 2).sort((a, b) => a.place - b.place).slice(0, 5);
  return (
    <>
      <header className="entete">
        <h1>Est‑ce vraiment mieux qu'en 2023 ?</h1>
        <p>Les deux modèles ont trié {entier(t.messages)} messages qu'ils n'avaient jamais vus, dont {t.negatifs} mécontents.</p>
      </header>
      <div className="chiffres">
        <div><b>{pourcent(t.trouves[t.choix])}</b><span>des mécontents trouvés en lisant 10 % des messages</span></div>
        <div><b>{pourcent(t.trouves.A)}</b><span>avec la recette de 2023</span></div>
        <div><b>+{entier(100 * t.gain)} points</b><span>gain probable entre {entier(100 * t.bas)} et {entier(100 * t.haut)} points</span></div>
      </div>
      <section>
        <h2>Lire plus, trouver plus</h2>
        <Courbes e={e} />
      </section>
      {manques && alertes && (
        <section>
          <h2>Là où il se trompe</h2>
          <div className="deux">
            <div>
              <h3>Mécontents placés trop bas</h3>
              <ul className="erreurs">{manques.map((m) => <li key={m.id}><p lang="en">{propre(m.texte)}</p><span>Position {entier(m.place + 1)} sur {entier(t.messages)}</span></li>)}</ul>
            </div>
            <div>
              <h3>Contents placés trop haut</h3>
              <ul className="erreurs">{alertes.map((m) => <li key={m.id}><p lang="en">{propre(m.texte)}</p><span>Position {m.place + 1}, parmi les {lus} premiers</span></li>)}</ul>
            </div>
          </div>
          <p className="note">Certaines étiquettes humaines sont discutables. Elles n'ont pas été corrigées.</p>
        </section>
      )}
      <p>Les règles ont été écrites avant le test. <a href="/guide/protocole/">Lire le protocole</a></p>
    </>
  );
}
