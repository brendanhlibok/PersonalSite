// Click-to-play YouTube videos: shows a thumbnail first, loads the player on click.
document.querySelectorAll('a.video').forEach((link) => {
  link.addEventListener('click', (event) => {
    // YouTube refuses to play inside pages opened straight from disk,
    // so when previewing locally the link just opens YouTube instead.
    if (location.protocol === 'file:' || event.ctrlKey || event.metaKey) return;
    event.preventDefault();

    const box = document.createElement('div');
    box.className = link.className;
    const start = link.dataset.start || 0;
    const player = document.createElement('iframe');
    player.src = `https://www.youtube-nocookie.com/embed/${link.dataset.video}?autoplay=1&start=${start}`;
    player.title = link.getAttribute('aria-label');
    player.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
    player.allowFullscreen = true;
    player.referrerPolicy = 'strict-origin-when-cross-origin';
    box.append(player);
    link.replaceWith(box);
  });
});
