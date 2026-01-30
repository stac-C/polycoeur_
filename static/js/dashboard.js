document.addEventListener('DOMContentLoaded', function () {
  // Simple Chart for admin traffic placeholder
  try {
    const ctx = document.getElementById('adminTrafficChart');
    if (ctx && typeof Chart !== 'undefined') {
      const labels = (window.ADMIN_TRAFFIC && window.ADMIN_TRAFFIC.labels) || ['J-6','J-5','J-4','J-3','J-2','J-1','Aujourd\'hui'];
      const data = (window.ADMIN_TRAFFIC && window.ADMIN_TRAFFIC.data) || [12, 19, 7, 14, 9, 24, 30];
      new Chart(ctx, {
        type: 'line',
        data: { labels: labels, datasets: [{ label: 'Visites', data: data, borderColor: '#0066CC', backgroundColor: 'rgba(0,102,204,0.08)', tension: 0.3 }] },
        options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } } }
      });
    }
  } catch (e) {
    console.warn('Chart init failed', e);
  }

  // Collapse/expand for cards with .collapsible class
  document.querySelectorAll('.card .card-toggle').forEach(function(btn){
    btn.addEventListener('click', function(){
      const card = btn.closest('.card');
      if (!card) return;
      card.classList.toggle('collapsed');
      btn.setAttribute('aria-expanded', String(!card.classList.contains('collapsed')));
    });
  });
});
