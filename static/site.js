const panels = [...document.querySelectorAll(".panel")];
const form = document.querySelector("#name-form");
const error = document.querySelector("#form-error");
const submitButton = document.querySelector("#submit-button");
let currentMessage = "";

function showPanel(id) {
  for (const panel of panels) {
    const active = panel.id === id;
    panel.hidden = !active;
    panel.classList.toggle("active", active);
  }
}

document.querySelector("#start-button").addEventListener("click", () => {
  showPanel("form-panel");
  document.querySelector("#first-name").focus();
});

document.querySelector("#back-button").addEventListener("click", () => showPanel("intro-panel"));

document.querySelector("#another-button").addEventListener("click", () => {
  form.reset();
  error.textContent = "";
  showPanel("form-panel");
  document.querySelector("#first-name").focus();
});

form.addEventListener("submit", async event => {
  event.preventDefault();
  error.textContent = "";
  submitButton.disabled = true;
  submitButton.textContent = "Préparation de tes vœux…";

  try {
    const response = await fetch("/api/wishes", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        firstName: form.elements.firstName.value,
        lastName: form.elements.lastName.value
      })
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Les vœux n'ont pas pu être préparés.");

    currentMessage = result.message;
    document.querySelector("#result-name").textContent = result.name;
    document.querySelector("#result-ending").textContent = result.ending;
    const list = document.querySelector("#wish-list");
    list.replaceChildren(...result.wishes.map(wish => {
      const item = document.createElement("li");
      item.textContent = wish;
      return item;
    }));
    document.querySelector("#copy-status").textContent = "";
    showPanel("result-panel");
  } catch (requestError) {
    error.textContent = requestError.message || "Une erreur est survenue. Réessaie dans un instant.";
  } finally {
    submitButton.disabled = false;
    submitButton.innerHTML = 'Lire mes vœux <span aria-hidden="true">→</span>';
  }
});

document.querySelector("#copy-button").addEventListener("click", async () => {
  const status = document.querySelector("#copy-status");
  try {
    await navigator.clipboard.writeText(currentMessage);
    status.textContent = "Tes vœux ont été copiés.";
  } catch {
    status.textContent = "La copie automatique n'est pas disponible sur cet appareil.";
  }
});
