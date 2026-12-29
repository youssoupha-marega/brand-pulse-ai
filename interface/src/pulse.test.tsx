import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { decouper, propre, trouves, type Message } from "./api";
import { Essayer } from "./Essayer";

afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

const m = (id: number, sentiment: 1 | 2 | 3, place_2023: number, place: number): Message => ({ id, texte: `t${id}`, sentiment, place_2023, place });
const pile = [m(0, 2, 2, 3), m(1, 3, 0, 2), m(2, 1, 3, 0), m(3, 1, 1, 1)];

test("le compteur suit l'ordre choisi", () => {
  expect(trouves(pile, "arrivee", 2)).toBe(0);
  expect(trouves(pile, "2023", 2)).toBe(1);
  expect(trouves(pile, "nouveau", 2)).toBe(2);
});

test("un message par ligne, 50 au plus, 500 caractères au plus", () => {
  expect(decouper(" a \n\n b\n")).toEqual(["a", "b"]);
  expect(decouper(Array(80).fill("x").join("\n"))).toHaveLength(50);
  expect(decouper("y".repeat(900))[0]).toHaveLength(500);
});

test("les codes HTML deviennent lisibles, une seule fois", () => {
  expect(propre("&quot;A&amp;B&quot;")).toBe('"A&B"');
  expect(propre("&amp;lt;")).toBe("&lt;");
  expect(propre("Designer\u0089Ûªs café")).toBe("Designer’s café");
});

test("un message collé reste du texte, jamais du code", async () => {
  const texte = "<img src=x onerror=alert(1)>";
  vi.stubGlobal("fetch", async (adresse: string) => ({
    ok: true,
    json: async () => (adresse === "/api/trier" ? [{ texte, note: 0.9 }] : { note: 0.9, mots: [{ mot: texte, effet: 1 }] }),
  }));
  render(<Essayer />);
  fireEvent.change(screen.getByLabelText("Vos messages"), { target: { value: texte } });
  fireEvent.click(screen.getByRole("button", { name: "Trier 1 message" }));
  expect(await screen.findByText("90 %", { normalizer: (s) => s.replace(/\s/g, " ") })).toBeTruthy();
  expect(document.querySelector(".messages img")).toBeNull();
});
