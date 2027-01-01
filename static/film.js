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

async function playFilm(result) {
  const run = ++filmRun;
  const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const pause = ms => new Promise(done => setTimeout(done, calm ? 50 : ms));
  const film = make("div", `film motion-${result.animation.card}`);
  film.style.setProperty("--h", HUES[result.animation.id] ?? 42);
  const thread = make("div", "thread");
  const skip = make("button", "film-button skip", "Passer");
  let skipped = false;
  skip.onclick = () => { skipped = true; };
  film.append(skip, make("p", "film-title", `${result.name}, voici ton année`), thread);
  document.body.append(film);
  document.body.classList.add("filming");

  for (const [index, entry] of result.resolutions.entries()) {
    const step = make("article", "step");
    step.append(make("small", "", `RÉSOLUTION ${index + 1}`), make("h2", "", entry.resolution),
      make("p", "", entry.reflection), make("p", "hint", `La piste : ${entry.suggestion}`));
    thread.append(step);
    if (!skipped) {
      step.scrollIntoView({ behavior: calm ? "auto" : "smooth", block: "center" });
      await pause(3800);
    }
    if (run !== filmRun) return;
  }
  skip.remove();
  const next = make("button", "film-button", "Continuer");
  film.append(next);
  next.scrollIntoView({ behavior: "smooth", block: "end" });
  next.onclick = () => showEnvelope(film, result);
}

function showEnvelope(film, result) {
  const stage = make("div", "stage");
  const envelope = make("button", "mail");
  envelope.setAttribute("aria-label", "Appuie pour ouvrir");
  envelope.append(make("span", "mail-paper", `Pour ${result.name}`), make("span", "mail-front"), make("span", "mail-flap"));
  const label = make("p", "film-title", "Appuie pour ouvrir");
  stage.append(envelope, label);
  film.replaceChildren(stage);
  film.scrollTop = 0;

  envelope.onclick = () => {
    envelope.disabled = true;
    envelope.classList.add("open");
    label.remove();
    setTimeout(() => {
      const sheet = make("div", "sheet", result.message);
      const copy = make("button", "film-button", "Copier ma lettre");
      copy.onclick = async () => {
        try {
          await navigator.clipboard.writeText(result.message);
          copy.textContent = "Copiée";
        } catch {
          copy.textContent = "Copie impossible ici";
        }
      };
      const again = make("button", "film-button", "Écrire une autre lettre");
      again.onclick = () => {
        filmRun += 1;
        film.remove();
        document.body.classList.remove("filming");
        document.querySelector("#another-button").click();
      };
      stage.append(sheet, copy, again);
      sheet.scrollIntoView({ behavior: "smooth", block: "start" });
    }, 1500);
  };
}
