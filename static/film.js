// Film : fil de lumière, puis enveloppe, puis message complet.
const HUES = { stardust: 42, petals: 345, comets: 205, "golden-rings": 36,
  "night-sky": 230, "soft-glow": 25, "falling-stars": 270, fireflies: 95 };
let filmRun = 0;

function make(tag, className, text) {
  const node = document.createElement(tag);
  node.className = className;
  if (text) node.textContent = text;
  return node;
}

function button(text, action) {
  const node = make("button", "film-button", text);
  node.type = "button";
  node.onclick = action;
  return node;
}

function playFilm(result) {
  const film = make("div", "film");
  film.style.setProperty("--h", HUES[result.animation.id] ?? 42);
  document.body.append(film);
  document.body.classList.add("filming");

  // Spirale : du centre vers l'extérieur.
  const points = Array.from({ length: 241 }, (_, i) => {
    const t = i / 240, angle = t * Math.PI * 5 - Math.PI / 2, radius = 18 + t * 122;
    return `${150 + radius * Math.cos(angle)} ${150 + radius * Math.sin(angle)}`;
  });
  const NS = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(NS, "svg");
  svg.setAttribute("viewBox", "0 0 300 300");
  svg.setAttribute("class", "spiral");
  const draw = (tag, cls) => {
    const node = document.createElementNS(NS, tag);
    node.setAttribute("class", cls);
    svg.append(node);
    return node;
  };
  const path = "M " + points.join(" L ");
  draw("path", "faint").setAttribute("d", path);
  const light = draw("path", "light");
  light.setAttribute("d", path);
  const card = make("article", "step");
  const nav = make("div", "nav");
  film.append(make("p", "film-title", `${result.name}, voici ton année`), svg, card, nav);

  const total = light.getTotalLength();
  const count = result.resolutions.length;
  const spots = result.resolutions.map((_, i) => total * (i + 1) / count);
  const dots = spots.map(length => {
    const point = light.getPointAtLength(length);
    const dot = draw("circle", "dot");
    dot.setAttribute("cx", point.x);
    dot.setAttribute("cy", point.y);
    dot.setAttribute("r", 6);
    return dot;
  });
  light.style.strokeDasharray = total;
  light.style.strokeDashoffset = total;

  let current = 0;
  function show(index) {
    current = index;
    const entry = result.resolutions[index];
    light.getBoundingClientRect();
    light.style.strokeDashoffset = total - spots[index];
    dots.forEach((dot, i) => {
      dot.classList.toggle("lit", i <= index);
      dot.classList.toggle("now", i === index);
    });
    card.replaceChildren(make("small", "", `RÉSOLUTION ${index + 1} SUR ${count}`), make("h2", "", entry.resolution),
      make("p", "", entry.reflection), make("p", "hint", `La piste : ${entry.suggestion}`));
    card.style.animation = "none";
    card.offsetHeight;
    card.style.animation = "";
    const back = button("← Précédent", () => show(current - 1));
    back.disabled = index === 0;
    nav.replaceChildren(back, index < count - 1
      ? button("Suivant →", () => show(current + 1))
      : button("Continuer", () => showEnvelope(film, result)));
    film.scrollTop = 0;
  }
  show(0);
}

function showEnvelope(film, result) {
  const stage = make("div", "stage");
  const envelope = button("", null);
  envelope.className = "mail";
  envelope.setAttribute("aria-label", "Ouvrir l'enveloppe");
  envelope.append(make("span", "mail-name", `Pour ${result.name}`), make("span", "mail-flap"), make("span", "seal", "H"));
  const label = make("p", "film-title", "Touche le sceau pour ouvrir");
  stage.append(envelope, label);
  film.replaceChildren(stage);
  film.scrollTop = 0;

  envelope.onclick = () => {
    envelope.disabled = true;
    envelope.classList.add("open");
    label.remove();
    setTimeout(() => {
      const scroll = make("div", "scroll");
      const body = make("div", "scroll-body");
      const inner = make("div", "scroll-inner");
      inner.append(make("div", "sheet", result.message));
      body.append(inner);
      scroll.append(make("div", "rod"), body, make("div", "rod"));
      const copy = button("Copier ma lettre", async () => {
        try {
          await navigator.clipboard.writeText(result.message);
          copy.textContent = "Copiée";
        } catch {
          copy.textContent = "Copie impossible ici";
        }
      });
      const again = button("Écrire une autre lettre", () => {
        film.remove();
        document.body.classList.remove("filming");
        document.querySelector("#another-button").click();
      });
      stage.replaceChildren(scroll, copy, again);
      scroll.getBoundingClientRect();
      scroll.classList.add("unrolled");
    }, 2100);
  };
}
