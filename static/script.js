const form = document.querySelector("form");
const progress = document.getElementById("progress");

form.addEventListener("submit", () => {
  progress.style.display = "block";
});
