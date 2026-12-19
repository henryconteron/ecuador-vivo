for (const disclosure of document.querySelectorAll(".home-videos details[data-tiktok-id]")) {
  disclosure.addEventListener("toggle", () => {
    const current = disclosure.querySelector("iframe");
    if (!disclosure.open) {
      current?.remove();
      return;
    }
    if (current) return;

    const id = disclosure.dataset.tiktokId;
    if (!/^\d{19}$/.test(id)) return;
    const player = document.createElement("iframe");
    player.src = `https://www.tiktok.com/player/v1/${id}?rel=0`;
    player.allow = "fullscreen";
    player.title = disclosure.closest("li").querySelector("h3").textContent;
    disclosure.append(player);
  });
}
