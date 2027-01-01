(async () => {
  const gallery = document.querySelector('.gallery-grid');
  if (!gallery) return;
  const response = await fetch('https://raw.githubusercontent.com/laurasaarineen/saari_ink/main/instagram.json', {cache:'no-cache'});
  if (!response.ok) return;
  const grid = document.createElement('div');
  grid.className = 'instagram-photos';
  gallery.before(grid);
  const seen = new Set();
  for (const {src,link} of (await response.json()).slice(0,12)) {
    if (!/^https:\/\/(www\.)?instagram\.com\/(p|reel)\/[\w-]+\/?$/.test(link) || seen.has(link)) continue;
    if (!/^https:\/\/[\w.-]+\.(cdninstagram\.com|fbcdn\.net|instagram\.com)\//i.test(src)) continue;
    seen.add(link);
    const a = document.createElement('a');
    a.href = link;
    a.hidden = true;
    const image = new Image();
    image.alt = document.documentElement.lang === 'fi' ? 'Lauran tatuointi – avaa Instagramissa' : 'Tattoo by Laura – open on Instagram';
    image.onload = () => { a.hidden = false; };
    image.onerror = () => a.remove();
    image.referrerPolicy = 'no-referrer';
    a.append(image);
    grid.append(a);
    image.src = src;
  }
})().catch(() => { /* The full static gallery remains available offline. */ });
