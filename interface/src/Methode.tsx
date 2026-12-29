const ETAPES = [
  ["Repérer les mots", "Le premier modèle regarde les mots et les suites de lettres. Il voit que « crash » et « crashing » se ressemblent."],
  ["Comprendre le sens", "Le second est un petit modèle de langue ouvert. Il rapproche deux phrases qui disent la même chose avec d'autres mots."],
  ["Mélanger les deux avis", "Chaque modèle classe les messages. On fait la moyenne des deux places."],
  ["Laisser décider une personne", "L'outil choisit quoi lire en premier. Il ne répond à personne et ne supprime rien."],
];

export function Methode() {
  return (
    <>
      <header className="entete">
        <h1>Deux avis valent mieux qu'un.</h1>
        <p>Un modèle connaît les mots, l'autre comprend le sens. Ensemble, ils trient mieux.</p>
      </header>
      <ol className="etapes">{ETAPES.map(([t, d]) => <li key={t}><h2>{t}</h2><p>{d}</p></li>)}</ol>
      <section>
        <h2>De 2023 à aujourd'hui</h2>
        <p>
          J'ai fait la première version en 2023, avec un SVM et Streamlit. Son code est toujours dans le dépôt. Cette version change
          la question : au lieu de deviner le sentiment de chaque message, elle aide à choisir lesquels lire.
        </p>
      </section>
      <section>
        <h2>Pour aller plus loin</h2>
        <div className="liens">
          <a href="/guide/"><strong>La documentation</strong><span>Données, protocole, résultats et limites</span></a>
          <a href="/api/docs"><strong>L'API</strong><span>Trier des messages depuis votre propre code</span></a>
          <a href="https://github.com/youssoupha-marega/brand-pulse-ai"><strong>Le code</strong><span>Python, ONNX, FastAPI et React</span></a>
        </div>
      </section>
    </>
  );
}
