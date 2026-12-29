import { useState } from "react";
import { entier, place, propre, trouves, useApi, type Message, type Ordre } from "./api";
import { Mots } from "./Mots";
import { Mur } from "./Mur";

const ORDRES: [Ordre, string][] = [["arrivee", "Ordre d'arrivée"], ["2023", "Mon modèle de 2023"], ["nouveau", "Nouveau modèle"]];
const ETIQUETTES = { 1: "Mécontent", 2: "Content", 3: "Neutre" } as const;

export function Tri() {
  const { donnees: pile, erreur } = useApi<Message[]>("/api/pile");
  const [ordre, setOrdre] = useState<Ordre>("arrivee");
  const [part, setPart] = useState(10);
  const [choisi, setChoisi] = useState<number | null>(null);
  if (erreur) return <p className="avis">Les messages ne répondent pas. Rechargez la page dans un instant.</p>;
  if (!pile) return <p className="avis">Lecture des messages…</p>;
  const lus = Math.round((pile.length * part) / 100);
  const total = pile.filter((m) => m.sentiment === 1).length;
  const n = trouves(pile, ordre, lus);
  const message = pile.find((m) => m.id === choisi);
  const tete = [...pile].sort((a, b) => place(a, ordre) - place(b, ordre)).slice(0, 8);
  return (
    <>
      <header className="entete">
        <h1>Trouvez les clients mécontents sans tout lire.</h1>
        <p>{entier(pile.length)} messages sont arrivés. Vous avez le temps d'en lire {entier(lus)}. Lesquels ouvrir en premier ?</p>
      </header>
      <div className="tableau">
        <div className="commandes">
          <div className="ordres" role="group" aria-label="Ordre de lecture">
            {ORDRES.map(([o, nom]) => <button key={o} aria-pressed={o === ordre} onClick={() => setOrdre(o)}>{nom}</button>)}
          </div>
          <div className="compteur" aria-live="polite">
            <b>{n}</b><span>mécontents trouvés sur {total},<br />en lisant {entier(lus)} messages</span>
          </div>
          <label className="budget">Messages lus : {part} %
            <input type="range" min={2} max={50} value={part} onChange={(e) => setPart(+e.target.value)} />
          </label>
          <p className="cles"><i className="c-mecontent" /> Mécontent <i className="c-calme" /> Content ou neutre <span>Les carrés pâles ne sont pas lus.</span></p>
        </div>
        <div>
          <Mur pile={pile} ordre={ordre} lus={lus} choisi={choisi} choisir={setChoisi} />
          <p className="lecture" aria-live="polite">
            {message
              ? <><strong>{ETIQUETTES[message.sentiment]}, en position {place(message, ordre) + 1}.</strong> <span lang="en">{propre(message.texte)}</span></>
              : "Chaque carré est un message. Touchez-en un pour le lire."}
          </p>
        </div>
      </div>
      <section>
        <h2>Les premiers messages à lire</h2>
        <p>{ordre === "nouveau" ? "Les mots surlignés font monter le message dans la pile." : "Choisissez « Nouveau modèle » pour voir les mots qui comptent."}</p>
        <ol className="messages">
          {tete.map((m) => (
            <li key={`${ordre}${m.id}`} className={m.sentiment === 1 ? "mecontent" : undefined}>
              <p lang="en">{ordre === "nouveau" ? <Mots texte={m.texte} /> : propre(m.texte)}</p>
              <span>{ETIQUETTES[m.sentiment]}</span>
            </li>
          ))}
        </ol>
        <p className="note">
          Vrais messages publics en anglais, du festival SXSW 2011. La couleur vient de personnes qui les ont lus, pas du modèle. Ces
          messages n'ont pas servi à l'apprentissage.
        </p>
      </section>
      <p className="suite"><a className="bouton" href="#/essayer">Trier vos propres messages</a></p>
    </>
  );
}
