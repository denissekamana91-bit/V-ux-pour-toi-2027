const panels = [...document.querySelectorAll(".panel")];
const form = document.querySelector("#name-form");
const error = document.querySelector("#form-error");
const submitButton = document.querySelector("#submit-button");
const wishFields = document.querySelector("#wish-fields");
const wishCount = document.querySelector("#wish-count");
const addWishButton = document.querySelector("#add-wish-button");
const envelopeStage = document.querySelector("#envelope-stage");
const envelopeButton = document.querySelector("#envelope-button");
const envelopeLetter = document.querySelector("#envelope-letter");
const anotherButton = document.querySelector("#another-button");
const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
let currentMessage = "";
let animationFrame;

function showPanel(id) {
  for (const panel of panels) {
    const active = panel.id === id;
    panel.hidden = !active;
    panel.classList.toggle("active", active);
  }
}

function updateWishCount() {
  const count = wishFields.querySelectorAll("textarea[name='resolution']").length;
  wishCount.textContent = `${count} sur 10`;
  addWishButton.hidden = count >= 10;
}

function addWishField() {
  const count = wishFields.querySelectorAll("textarea[name='resolution']").length;
  if (count >= 10) return;

  const next = count + 1;
  const row = document.createElement("div");
  row.className = "wish-row wish-row-extra";

  const label = document.createElement("label");
  label.htmlFor = `wish-${next}`;
  label.textContent = `Résolution ${next}`;

  const textarea = document.createElement("textarea");
  textarea.id = `wish-${next}`;
  textarea.name = "resolution";
  textarea.maxLength = 160;
  textarea.placeholder = "Une autre résolution qui te ressemble…";
  textarea.required = true;

  const remove = document.createElement("button");
  remove.className = "remove-wish";
  remove.type = "button";
  remove.setAttribute("aria-label", `Retirer la résolution ${next}`);
  remove.textContent = "×";
  remove.addEventListener("click", () => {
    row.remove();
    renumberWishFields();
  });

  row.append(label, textarea, remove);
  wishFields.append(row);
  updateWishCount();
  textarea.focus();
}

function renumberWishFields() {
  const rows = [...wishFields.querySelectorAll(".wish-row")];
  rows.forEach((row, index) => {
    const number = index + 1;
    row.querySelector("label").textContent = `Résolution ${number}`;
    row.querySelector("label").htmlFor = `wish-${number}`;
    const textarea = row.querySelector("textarea");
    textarea.id = `wish-${number}`;
    const remove = row.querySelector(".remove-wish");
    if (remove) remove.setAttribute("aria-label", `Retirer la résolution ${number}`);
  });
  updateWishCount();
}

document.querySelector("#start-button").addEventListener("click", () => {
  showPanel("form-panel");
  document.querySelector("#first-name").focus();
});

document.querySelector("#back-button").addEventListener("click", () => showPanel("intro-panel"));
addWishButton.addEventListener("click", addWishField);

document.querySelector("#another-button").addEventListener("click", () => {
  form.reset();
  [...wishFields.querySelectorAll(".wish-row-extra")].forEach(row => row.remove());
  renumberWishFields();
  error.textContent = "";
  document.body.removeAttribute("data-animation");
  decorate("");
  document.querySelectorAll(".floater").forEach(item => item.remove());
  envelopeStage.hidden = true;
  envelopeStage.classList.remove("opened");
  envelopeButton.classList.remove("is-open");
  envelopeButton.disabled = false;
  envelopeButton.setAttribute("aria-expanded", "false");
  envelopeLetter.hidden = true;
  envelopeLetter.classList.remove("revealed");
  anotherButton.hidden = true;
  showPanel("form-panel");
  document.querySelector("#first-name").focus();
});

function wait(milliseconds) {
  return new Promise(resolve => window.setTimeout(resolve, milliseconds));
}

function prepareResolutionTrail() {
  const flow = document.querySelector("#resolution-flow");
  const svg = document.querySelector("#resolution-trail");
  const cards = [...document.querySelectorAll("#resolution-cards .resolution-card")];
  const top = flow.getBoundingClientRect().top;
  const height = flow.scrollHeight;
  const points = cards.map(card => {
    const bounds = card.getBoundingClientRect();
    return bounds.top - top + bounds.height / 2;
  });
  svg.setAttribute("viewBox", `0 0 48 ${height}`);
  svg.setAttribute("height", String(height));
  svg.replaceChildren();
  let d = "M 20 0";
  let last = 0;
  points.forEach((y, index) => {
    d += ` Q ${index % 2 ? 44 : -4} ${(last + y) / 2} 20 ${y}`;
    last = y;
  });
  const wire = document.createElementNS("http://www.w3.org/2000/svg", "path");
  wire.setAttribute("d", d);
  wire.setAttribute("pathLength", "1");
  wire.classList.add("trail-spine");
  svg.append(wire);
  const bulbs = points.map(y => {
    const bulb = document.createElementNS("http://www.w3.org/2000/svg", "circle");
    bulb.setAttribute("cx", "20");
    bulb.setAttribute("cy", String(y));
    bulb.setAttribute("r", "7");
    bulb.classList.add("bulb");
    svg.append(bulb);
    return bulb;
  });
  return { cards, bulbs, wire };
}

async function revealEnvelope({ cards, bulbs, wire }) {
  const pause = time => wait(reduceMotion.matches ? 0 : time);
  for (const [index, card] of cards.entries()) {
    // Le fil s'allume jusqu'à l'ampoule, puis le message apparaît.
    wire.style.strokeDashoffset = String(1 - (index + 1) / cards.length);
    await pause(700);
    if (!card.isConnected) return;
    bulbs[index].classList.add("on");
    card.classList.add("lit");
    card.scrollIntoView({ behavior: reduceMotion.matches ? "instant" : "smooth", block: "center" });
    await pause(1800);
  }
  if (!cards[0].isConnected) return;
  envelopeStage.hidden = false;
  envelopeStage.classList.add("visible");
  envelopeStage.scrollIntoView({ behavior: reduceMotion.matches ? "instant" : "smooth", block: "center" });
}

// Chaque style d'animation a ses symboles qui flottent sur la page.
const THEME_SYMBOLS = {
  "stardust": "✦", "petals": "🌸", "comets": "☄️", "golden-rings": "◯",
  "night-sky": "★", "soft-glow": "●", "falling-stars": "✨", "fireflies": "•"
};

function decorate(theme) {
  document.querySelectorAll(".floater").forEach(item => item.remove());
  if (reduceMotion.matches) return;
  for (let index = 0; index < 18; index += 1) {
    const item = document.createElement("span");
    item.className = "floater";
    item.setAttribute("aria-hidden", "true");
    item.textContent = THEME_SYMBOLS[theme] || "✦";
    item.style.left = `${Math.random() * 96}%`;
    item.style.animationDuration = `${7 + Math.random() * 9}s`;
    item.style.animationDelay = `${-Math.random() * 12}s`;
    document.body.append(item);
  }
}

function starPath(context, x, y, radius, points = 5) {
  context.beginPath();
  for (let point = 0; point < points * 2; point += 1) {
    const angle = point * Math.PI / points - Math.PI / 2;
    const distance = point % 2 ? radius * 0.42 : radius;
    const px = x + Math.cos(angle) * distance;
    const py = y + Math.sin(angle) * distance;
    if (point === 0) context.moveTo(px, py);
    else context.lineTo(px, py);
  }
  context.closePath();
}

function celebrate(animation) {
  if (reduceMotion.matches) return;
  const canvas = document.querySelector("#celebration");
  const context = canvas.getContext("2d");
  const pixelRatio = Math.min(window.devicePixelRatio || 1, 2);
  const width = window.innerWidth;
  const height = window.innerHeight;
  canvas.width = width * pixelRatio;
  canvas.height = height * pixelRatio;
  context.setTransform(pixelRatio, 0, 0, pixelRatio, 0, 0);

  if (animationFrame) cancelAnimationFrame(animationFrame);
  const palette = animation === "petals"
    ? ["#dca6a2", "#e7c2a3", "#a9b69f", "#f1dfbd"]
    : animation === "comets"
      ? ["#e6c991", "#d1dfed", "#b2c7ca", "#fff4d8"]
      : ["#e6c991", "#f7f2e7", "#a9c5b5", "#c5b5d7"];
  const particles = Array.from({ length: animation === "golden-rings" ? 9 : 115 }, (_, index) => ({
    x: animation === "golden-rings" ? width / 2 : Math.random() * width,
    y: animation === "golden-rings" ? height * (0.32 + index * 0.04) : height * (0.15 + Math.random() * 0.46),
    vx: (Math.random() - 0.5) * (animation === "comets" ? 1.6 : 0.7),
    vy: animation === "petals" || animation === "falling-stars" ? 0.55 + Math.random() * 1.3 : -1.6 - Math.random() * 2.4,
    size: 2 + Math.random() * (animation === "golden-rings" ? 17 : 3.5),
    angle: Math.random() * Math.PI * 2,
    spin: (Math.random() - 0.5) * 0.08,
    life: 130 + Math.random() * 90,
    color: palette[Math.floor(Math.random() * palette.length)]
  }));
  const started = performance.now();

  function draw(now) {
    context.clearRect(0, 0, width, height);
    const elapsed = now - started;
    for (const particle of particles) {
      particle.x += particle.vx;
      particle.y += particle.vy;
      particle.angle += particle.spin;
      particle.life -= 1;
      if (particle.y < -10 && particle.vy < 0) particle.y = height + 10;
      if (particle.y > height + 10 && particle.vy > 0) particle.y = -10;
      context.globalAlpha = Math.min(1, particle.life / 35) * Math.max(0, 1 - elapsed / 6500);
      context.fillStyle = particle.color;
      context.strokeStyle = particle.color;

      if (animation === "golden-rings") {
        context.lineWidth = 1.2;
        context.beginPath();
        context.arc(particle.x, particle.y, (elapsed / 30 + particle.size) % 46, 0, Math.PI * 2);
        context.stroke();
      } else if (animation === "comets" || animation === "falling-stars") {
        context.lineWidth = particle.size * 0.7;
        context.beginPath();
        context.moveTo(particle.x, particle.y);
        context.lineTo(particle.x - particle.vx * 15, particle.y - particle.vy * 9);
        context.stroke();
      } else {
        context.save();
        context.translate(particle.x, particle.y);
        context.rotate(particle.angle);
        if (animation === "petals") {
          context.beginPath();
          context.ellipse(0, 0, particle.size * 1.45, particle.size * 0.55, 0, 0, Math.PI * 2);
          context.fill();
        } else if (animation === "night-sky") {
          starPath(context, 0, 0, particle.size * 1.8);
          context.fill();
        } else if (animation === "fireflies" || animation === "soft-glow") {
          context.shadowBlur = animation === "fireflies" ? 14 : 22;
          context.shadowColor = particle.color;
          context.beginPath();
          context.arc(0, 0, particle.size * (animation === "soft-glow" ? 1.7 : 0.8), 0, Math.PI * 2);
          context.fill();
        } else {
          context.beginPath();
          context.arc(0, 0, particle.size, 0, Math.PI * 2);
          context.fill();
        }
        context.restore();
      }
    }
    context.globalAlpha = 1;
    if (elapsed < 6500) animationFrame = requestAnimationFrame(draw);
    else {
      animationFrame = null;
      context.clearRect(0, 0, width, height);
    }
  }

  animationFrame = requestAnimationFrame(draw);
}

function startFireworks() {
  if (reduceMotion.matches) return () => {};
  const canvas = document.querySelector("#celebration");
  const context = canvas.getContext("2d");
  let particles = [];
  let frame;
  let burstTimer;
  let mode = "fireworks";
  let ending = "";
  let started = 0;
  const colors = ["#e6c991", "#fff3d4", "#a9c5b5", "#d9b6c8", "#d4d9f0"];

  function resize() {
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = window.innerWidth * ratio;
    canvas.height = window.innerHeight * ratio;
    context.setTransform(ratio, 0, 0, ratio, 0, 0);
  }

  function burst(x, y, count = 64) {
    for (let index = 0; index < count; index += 1) {
      const angle = Math.random() * Math.PI * 2;
      const speed = 0.6 + Math.random() * 2.4;
      particles.push({
        x, y, vx: Math.cos(angle) * speed, vy: Math.sin(angle) * speed,
        life: mode === "ending" ? 145 + Math.random() * 95 : 60 + Math.random() * 45,
        size: 1 + Math.random() * 2.4,
        color: colors[Math.floor(Math.random() * colors.length)],
        angle: Math.random() * Math.PI * 2
      });
    }
    if (!frame) frame = requestAnimationFrame(draw);
  }

  function draw(now) {
    // Fondu progressif : chaque particule laisse une traînée lumineuse.
    context.globalCompositeOperation = "destination-out";
    context.globalAlpha = 0.22;
    context.fillStyle = "#000";
    context.fillRect(0, 0, window.innerWidth, window.innerHeight);
    context.globalCompositeOperation = "lighter";
    const elapsed = now - started;
    particles = particles.filter(particle => particle.life > 0);
    for (const particle of particles) {
      particle.x += particle.vx;
      particle.y += particle.vy;
      particle.life -= 1;
      particle.vy += mode === "fireworks" || ending === "petals" ? 0.012 : 0;
      context.globalAlpha = Math.min(1, particle.life / 24) * (mode === "ending" ? Math.max(0, 1 - elapsed / 7000) : 0.72);
      context.fillStyle = particle.color;
      context.strokeStyle = particle.color;

      if (mode === "fireworks" || ending === "sparkle" || ending === "rings") {
        context.beginPath();
        context.arc(particle.x, particle.y, ending === "rings" ? (now / 48 + particle.size) % 42 : particle.size, 0, Math.PI * 2);
        if (ending === "rings") context.stroke();
        else context.fill();
      } else if (ending === "comets" || ending === "meteors") {
        context.lineWidth = particle.size * 0.8;
        context.beginPath();
        context.moveTo(particle.x, particle.y);
        context.lineTo(particle.x - particle.vx * 9, particle.y - particle.vy * 7);
        context.stroke();
      } else {
        context.save();
        context.translate(particle.x, particle.y);
        context.rotate(particle.angle);
        if (ending === "petals") {
          context.beginPath();
          context.ellipse(0, 0, particle.size * 1.8, particle.size * 0.8, 0, 0, Math.PI * 2);
          context.fill();
        } else if (ending === "stars") {
          starPath(context, 0, 0, particle.size * 2.3);
          context.fill();
        } else {
          context.shadowBlur = ending === "fireflies" ? 18 : 28;
          context.shadowColor = particle.color;
          context.beginPath();
          context.arc(0, 0, particle.size * 1.5, 0, Math.PI * 2);
          context.fill();
        }
        context.restore();
      }
    }
    context.globalAlpha = 1;

    if (mode === "ending" && (elapsed > 7000 || particles.length === 0)) {
      frame = null;
      context.clearRect(0, 0, window.innerWidth, window.innerHeight);
      return;
    }
    frame = particles.length ? requestAnimationFrame(draw) : null;
    if (!frame) context.clearRect(0, 0, window.innerWidth, window.innerHeight);
  }

  window.addEventListener("resize", resize);
  resize();
  burstTimer = window.setInterval(() => {
    if (mode !== "fireworks") return;
    burst(window.innerWidth * (0.18 + Math.random() * 0.64), window.innerHeight * (0.12 + Math.random() * 0.43));
  }, 1080);
  burst(window.innerWidth * 0.33, window.innerHeight * 0.28);
  burst(window.innerWidth * 0.68, window.innerHeight * 0.2);
  burst(window.innerWidth * 0.51, window.innerHeight * 0.36, 44);

  return effect => {
    window.clearInterval(burstTimer);
    mode = "ending";
    ending = effect;
    started = performance.now();
    particles = [];
    if (effect === "rings") {
      for (let index = 0; index < 12; index += 1) {
        particles.push({
          x: window.innerWidth * (0.15 + index * 0.065),
          y: window.innerHeight * 0.48,
          vx: 0, vy: 0, life: 150, size: 8 + index * 2,
          color: colors[index % colors.length], angle: 0
        });
      }
    } else {
      burst(window.innerWidth * 0.5, window.innerHeight * 0.42, 105);
      if (effect === "comets") {
        for (const particle of particles) {
          particle.vx = (Math.random() - 0.5) * 1.8;
          particle.vy = -1.5 - Math.random() * 2.5;
        }
      } else if (effect === "meteors") {
        for (const particle of particles) {
          particle.vx = 2 + Math.random() * 2;
          particle.vy = 1.2 + Math.random() * 2.1;
        }
      }
    }
    if (!frame) frame = requestAnimationFrame(draw);
  };
}

const playEndingAnimation = startFireworks();

form.addEventListener("submit", async event => {
  event.preventDefault();
  error.textContent = "";
  const resolutions = [...wishFields.querySelectorAll("textarea[name='resolution']")]
    .map(field => field.value.trim())
    .filter(Boolean);
  if (resolutions.length < 5 || resolutions.length > 10) {
    error.textContent = "Écris entre 5 et 10 résolutions avant de continuer.";
    return;
  }

  submitButton.disabled = true;
  submitButton.textContent = "Je prépare ton message…";

  try {
    const response = await fetch("/api/resolutions", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        firstName: form.elements.firstName.value,
        lastName: form.elements.lastName.value,
        resolutions
      })
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Le message n'a pas pu être préparé.");

    currentMessage = result.message;
    document.querySelector("#result-name").textContent = result.name;
    document.querySelector("#result-intro").textContent = result.intro;
    document.querySelector("#result-ending").textContent = result.ending;
    document.querySelector("#final-encouragement").textContent = result.encouragement;
    const list = document.querySelector("#resolution-cards");
    list.replaceChildren(...result.resolutions.map((entry, index) => {
      const card = document.createElement("article");
      card.className = "resolution-card";
      card.dataset.motion = result.animation.card;
      card.style.setProperty("--card-delay", "0ms");

      const number = document.createElement("span");
      number.className = "resolution-number";
      number.textContent = `RÉSOLUTION ${String(index + 1).padStart(2, "0")}`;

      const title = document.createElement("h2");
      title.textContent = entry.resolution;

      const reflection = document.createElement("p");
      reflection.className = "resolution-reflection";
      reflection.textContent = entry.reflection;

      const suggestion = document.createElement("p");
      suggestion.className = "resolution-suggestion";
      const suggestionLabel = document.createElement("span");
      suggestionLabel.textContent = "UNE PETITE PISTE";
      const suggestionText = document.createElement("span");
      suggestionText.textContent = entry.suggestion;
      suggestion.append(suggestionLabel, suggestionText);

      card.append(number, title, reflection, suggestion);
      return card;
    }));
    document.querySelector("#copy-status").textContent = "";
    document.body.dataset.animation = result.animation.id;
    decorate(result.animation.id);
    envelopeStage.hidden = true;
    envelopeStage.classList.remove("visible", "opened");
    envelopeButton.classList.remove("is-open");
    envelopeButton.disabled = false;
    envelopeButton.setAttribute("aria-expanded", "false");
    envelopeLetter.hidden = true;
    envelopeLetter.classList.remove("revealed");
    anotherButton.hidden = true;
    showPanel("result-panel");
    playFilm(result);
  } catch (requestError) {
    error.textContent = requestError.message || "Une erreur est survenue. Réessaie dans un instant.";
  } finally {
    submitButton.disabled = false;
    submitButton.textContent = "Composer mon message";
  }
});

envelopeButton.addEventListener("click", async () => {
  if (envelopeButton.disabled) return;
  envelopeButton.disabled = true;
  envelopeButton.classList.add("is-open");
  envelopeButton.setAttribute("aria-expanded", "true");
  envelopeStage.classList.add("opened");
  envelopeButton.querySelector(".envelope-action").textContent = "Ton enveloppe est ouverte";
  await wait(reduceMotion.matches ? 0 : 620);
  envelopeLetter.hidden = false;
  envelopeLetter.classList.add("revealed");
  envelopeLetter.scrollIntoView({
    behavior: reduceMotion.matches ? "instant" : "smooth",
    block: "center"
  });
  anotherButton.hidden = false;
});

document.querySelector("#copy-button").addEventListener("click", async () => {
  const status = document.querySelector("#copy-status");
  try {
    await navigator.clipboard.writeText(currentMessage);
    status.textContent = "Ton message a été copié.";
  } catch {
    status.textContent = "La copie automatique n'est pas disponible sur cet appareil.";
  }
});

updateWishCount();

// Ciel étoilé scintillant avec étoiles filantes.
function startStarfield() {
  if (reduceMotion.matches) return;
  const canvas = document.createElement("canvas");
  canvas.id = "starfield";
  canvas.setAttribute("aria-hidden", "true");
  document.body.prepend(canvas);
  const context = canvas.getContext("2d");
  const stars = Array.from({ length: 120 }, () => ({
    x: Math.random(), y: Math.random(), r: 0.4 + Math.random() * 1.4, phase: Math.random() * 6.28
  }));
  let shooting = null;
  function resize() {
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
  }
  function draw(now) {
    context.clearRect(0, 0, canvas.width, canvas.height);
    context.fillStyle = "#fff4d8";
    for (const star of stars) {
      context.globalAlpha = 0.25 + 0.65 * Math.abs(Math.sin(now / 900 + star.phase));
      context.beginPath();
      context.arc(star.x * canvas.width, star.y * canvas.height, star.r, 0, 6.29);
      context.fill();
    }
    if (!shooting && Math.random() < 0.006) {
      shooting = { x: Math.random() * canvas.width * 0.7, y: Math.random() * canvas.height * 0.4, life: 50 };
    }
    if (shooting) {
      shooting.x += 9;
      shooting.y += 4;
      shooting.life -= 1;
      const tail = context.createLinearGradient(shooting.x - 90, shooting.y - 40, shooting.x, shooting.y);
      tail.addColorStop(0, "transparent");
      tail.addColorStop(1, "#fff4d8");
      context.globalAlpha = shooting.life / 50;
      context.strokeStyle = tail;
      context.lineWidth = 2;
      context.beginPath();
      context.moveTo(shooting.x - 90, shooting.y - 40);
      context.lineTo(shooting.x, shooting.y);
      context.stroke();
      if (shooting.life <= 0) shooting = null;
    }
    requestAnimationFrame(draw);
  }
  window.addEventListener("resize", resize);
  resize();
  requestAnimationFrame(draw);
}

startStarfield();
