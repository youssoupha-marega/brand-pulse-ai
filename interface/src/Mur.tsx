import { useEffect, useRef } from "react";
import { place, type Message, type Ordre } from "./api";

const DUREE = 1300;

/** Un carré par message. Les carrés glissent vers leur nouvelle place quand l'ordre change. */
export function Mur({ pile, ordre, lus, choisi, choisir }: {
  pile: Message[]; ordre: Ordre; lus: number; choisi: number | null; choisir: (id: number) => void;
}) {
  const toile = useRef<HTMLCanvasElement>(null);
  const positions = useRef<Float32Array | null>(null);
  const grille = useRef({ pas: 1, colonnes: 1 });

  useEffect(() => {
    const c = toile.current!;
    const g = c.getContext("2d");
    if (!g) return;
    const calme = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    let image = 0;
    const cibles = pile.map((m) => place(m, ordre));

    const dessiner = (anime: boolean) => {
      const largeur = c.clientWidth;
      const colonnes = Math.max(24, Math.min(56, Math.floor(largeur / 13)));
      const pas = largeur / colonnes;
      const hauteur = Math.ceil(pile.length / colonnes) * pas;
      const echelle = window.devicePixelRatio || 1;
      c.style.height = `${hauteur}px`;
      c.width = largeur * echelle;
      c.height = hauteur * echelle;
      grille.current = { pas, colonnes };
      const style = getComputedStyle(c);
      const teintes = { 1: style.getPropertyValue("--mecontent"), autre: style.getPropertyValue("--calme"), trait: style.getPropertyValue("--encre") };
      const depart = positions.current?.length === pile.length * 2 ? positions.current.slice() : null;
      const debut = performance.now();

      const peindre = (maintenant: number) => {
        const p = anime && depart && !calme ? Math.min(1, (maintenant - debut) / DUREE) : 1;
        const doux = p < 0.5 ? 4 * p ** 3 : 1 - (-2 * p + 2) ** 3 / 2;
        const ici = new Float32Array(pile.length * 2);
        g.setTransform(echelle, 0, 0, echelle, 0, 0);
        g.clearRect(0, 0, largeur, hauteur);
        for (const mecontent of [false, true]) {
          pile.forEach((m, i) => {
            const cx = cibles[i] % colonnes, cy = Math.floor(cibles[i] / colonnes);
            const x = depart ? depart[2 * i] + (cx - depart[2 * i]) * doux : cx;
            const y = depart ? depart[2 * i + 1] + (cy - depart[2 * i + 1]) * doux : cy;
            ici[2 * i] = x; ici[2 * i + 1] = y;
            if ((m.sentiment === 1) !== mecontent) return;
            g.globalAlpha = cibles[i] < lus ? 1 : mecontent ? 0.5 : 0.3;
            g.fillStyle = mecontent ? teintes[1] : teintes.autre;
            const marge = pas * 0.1;
            g.beginPath();
            g.roundRect(x * pas + marge, y * pas + marge, pas - 2 * marge, pas - 2 * marge, pas * 0.22);
            g.fill();
            if (m.id === choisi) { g.globalAlpha = 1; g.strokeStyle = teintes.trait; g.lineWidth = 2; g.stroke(); }
          });
        }
        positions.current = ici;
        if (p < 1) image = requestAnimationFrame(peindre);
      };
      image = requestAnimationFrame(peindre);
    };

    dessiner(true);
    const taille = () => { positions.current = null; dessiner(false); };
    window.addEventListener("resize", taille);
    return () => { cancelAnimationFrame(image); window.removeEventListener("resize", taille); };
  }, [pile, ordre, lus, choisi]);

  const toucher = (e: React.MouseEvent<HTMLCanvasElement>) => {
    const { pas, colonnes } = grille.current;
    const r = e.currentTarget.getBoundingClientRect();
    const rang = Math.floor((e.clientY - r.top) / pas) * colonnes + Math.floor((e.clientX - r.left) / pas);
    const m = pile.find((x) => place(x, ordre) === rang);
    if (m) choisir(m.id);
  };
  return <canvas ref={toile} className="mur" onClick={toucher} role="img" aria-label="Un carré par message. Les messages mécontents sont en couleur." />;
}
