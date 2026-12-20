// Shorts strip: previous/next buttons and arrow keys
(function () {
  var reel = document.getElementById('reel');
  if (!reel) return;
  var step = function (d) { reel.scrollBy({ left: d * 210, behavior: 'smooth' }); };
  var p = document.getElementById('prev'), n = document.getElementById('next');
  if (p) p.addEventListener('click', function () { step(-1); });
  if (n) n.addEventListener('click', function () { step(1); });
  reel.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowRight') step(1);
    if (e.key === 'ArrowLeft') step(-1);
  });
})();
