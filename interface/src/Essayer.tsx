import { useState } from "react";
import { decouper, lire, pourcent, propre, type Trie } from "./api";
import { Mots } from "./Mots";

const EXEMPLES = `Loved the demo today, great job team!
The new update deleted all my photos. Fix this now.
What time does the store open tomorrow?
Third time I call about this bill and nobody can help me.
Battery lasts two hours. Not what you promised.
Just picked up my order, thank you!
Great, another crash. Exactly what I needed today.`;

export function Essayer() {
  const [texte, setTexte] = useState(EXEMPLES);
  const [tries, setTries] = useState<Trie[] | null>(null);
  const [etat, setEtat] = useState<"" | "attente" | string>("");
  const messages = decouper(texte);
  const trier = async () => {
    setEtat("attente");
    try { setTries(await lire<Trie[]>("/api/trier", { messages })); setEtat(""); }
    catch (e) { setEtat((e as Error).message); }
  };
  return (
    <>
      <header className="entete">
        <h1>Triez vos messages.</h1>
        <p>Un message par ligne, en anglais, 50 au plus. Ils ne sont ni gardés ni publiés.</p>
      </header>
      <div className="essai">
        <div>
          <label htmlFor="textes">Vos messages</label>
          <textarea id="textes" lang="en" rows={11} value={texte} onChange={(e) => setTexte(e.target.value)} />
          <button className="principal" disabled={!messages.length || etat === "attente"} onClick={trier}>
            {etat === "attente" ? "Tri en cours…" : `Trier ${messages.length} message${messages.length > 1 ? "s" : ""}`}
          </button>
          {etat && etat !== "attente" && <p role="alert">{etat}</p>}
        </div>
        <div aria-live="polite">
          {tries ? (
            <ol className="messages">
              {tries.map((t, i) => (
                <li key={`${i}${t.texte}`}>
                  <p lang="en">{i < 5 ? <Mots texte={t.texte} /> : propre(t.texte)}</p>
                  <div className="note-barre" title="Part des messages du festival moins mécontents que celui-ci">
                    <i style={{ width: pourcent(t.note).replace(/\s/g, "") }} /><b>{pourcent(t.note)}</b>
                  </div>
                </li>
              ))}
            </ol>
          ) : <p className="avis">Le plus mécontent arrivera en haut.</p>}
          {tries && <p className="note">90 % veut dire : plus mécontent que 90 % des messages du festival. Le modèle se trompe souvent, surtout avec l'ironie.</p>}
        </div>
      </div>
    </>
  );
}
