import { useEffect, useState } from "react";

export type Message = { id: number; texte: string; sentiment: 1 | 2 | 3; place_2023: number; place: number };
export type Trie = { texte: string; note: number };
export type Explication = { note: number; mots: { mot: string; effet: number }[] };
export type Test = {
  messages: number; negatifs: number; choix: string; trouves: Record<string, number>;
  gain: number; bas: number; haut: number; courbes: Record<string, number[]>;
};
export type Evaluation = { reglage: { validation_croisee: Record<string, number>; messages: number }; test: Test };
export type Ordre = "arrivee" | "2023" | "nouveau";

export async function lire<T>(adresse: string, corps?: unknown): Promise<T> {
  const r = await fetch(adresse, corps === undefined ? undefined : {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(corps),
  });
  const j = await r.json();
  if (!r.ok) throw new Error(typeof j.detail === "string" ? j.detail : "Le serveur a refusé la demande.");
  return j;
}

export function useApi<T>(adresse: string) {
  const [etat, setEtat] = useState<{ donnees?: T; erreur?: string }>({});
  useEffect(() => {
    let actif = true;
    lire<T>(adresse)
      .then((donnees) => actif && setEtat({ donnees }))
      .catch((e: Error) => actif && setEtat({ erreur: e.message }));
    return () => { actif = false; };
  }, [adresse]);
  return etat;
}

export const entier = (v: number) => v.toLocaleString("fr-CA", { maximumFractionDigits: 0 });
export const pourcent = (v: number) => v.toLocaleString("fr-CA", { style: "percent", maximumFractionDigits: 0 });

/** Place de chaque message pour l'ordre choisi. */
export const place = (m: Message, ordre: Ordre) => (ordre === "arrivee" ? m.id : ordre === "2023" ? m.place_2023 : m.place);

/** Messages mécontents parmi les `lus` premiers. */
export const trouves = (pile: Message[], ordre: Ordre, lus: number) =>
  pile.filter((m) => m.sentiment === 1 && place(m, ordre) < lus).length;

/** Remet les textes lisibles : le fichier d'origine garde des codes HTML et des caractères abîmés. */
export function propre(texte: string): string {
  const codes: Record<string, string> = { "&quot;": '"', "&amp;": "&", "&lt;": "<", "&gt;": ">", "&#39;": "'" };
  return texte
    .replace(/&(quot|amp|lt|gt|#39);/g, (c) => codes[c])
    .replace(/\u0089?Ûª/g, "’")
    .replace(/\u0089?Û[\u0080-\u00ff_]?/g, " ")
    .replace(/[\u0080-\u009f]/g, "");
}

/** Découpe les messages collés : un par ligne, sans les lignes vides. */
export const decouper = (texte: string) =>
  texte.split("\n").map((l) => l.trim().slice(0, 500)).filter(Boolean).slice(0, 50);
