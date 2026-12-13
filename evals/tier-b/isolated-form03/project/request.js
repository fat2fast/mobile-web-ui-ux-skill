const form = document.querySelector("form");
const statusLine = document.querySelector("#status");
const send = form.querySelector("button");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  send.disabled = true;
  statusLine.textContent = "Sending…";
  try {
    const response = await fetch(form.action, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(Object.fromEntries(new FormData(form)))
    });
    const result = await response.json();
    statusLine.textContent = response.ok ? "Receipt: " + result.receipt : result.message;
  } catch {
    statusLine.textContent = "Cannot send the request. Try again.";
  } finally {
    send.disabled = false;
  }
});
