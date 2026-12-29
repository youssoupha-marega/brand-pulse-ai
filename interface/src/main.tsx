import { StrictMode, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { Essayer } from "./Essayer";
import { Methode } from "./Methode";
import { Preuves } from "./Preuves";
import { Tri } from "./Tri";
import "./style.css";

const PAGES = {
  "#/": ["La pile", Tri],
  "#/essayer": ["Essayer", Essayer],
  "#/preuves": ["Les preuves", Preuves],
  "#/methode": ["Méthode", Methode],
} as const;

function Application() {
  const [adresse, setAdresse] = useState(window.location.hash);
  useEffect(() => {
    const changer = () => {
      setAdresse(window.location.hash);
      window.scrollTo(0, 0);
    };
    window.addEventListener("hashchange", changer);
    return () => window.removeEventListener("hashchange", changer);
  }, []);
  const active = adresse in PAGES ? (adresse as keyof typeof PAGES) : "#/";
  const Page = PAGES[active][1];
  return (
    <>
      <nav>
        <a className="marque" href="#/">
          <svg viewBox="0 0 32 32" aria-hidden="true"><path d="M2 17h7l4-10 5 18 4-8h8" /></svg>
          Brand Pulse
        </a>
        <div>
          {Object.entries(PAGES).map(([lien, [nom]]) => (
            <a key={lien} href={lien} aria-current={lien === active ? "page" : undefined}>{nom}</a>
          ))}
        </div>
      </nav>
      <main><Page /></main>
      <footer>
        <p>
          Messages publics du festival SXSW 2011, <a href="https://www.kaggle.com/datasets/tanyadayanand/analyzing-sentiments-related-to-various-products">jeu de données Kaggle</a>.
          Projet indépendant, sans lien avec les marques citées. Réalisé par <a href="https://www.youssouphamarega.com">Youssoupha Marega</a>.
        </p>
      </footer>
    </>
  );
}

createRoot(document.getElementById("racine")!).render(<StrictMode><Application /></StrictMode>);
