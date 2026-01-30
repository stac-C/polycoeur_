// Utility helpers for dashboard charts
window.DashboardCharts = (function(){
  function coerceArray(arr){
    return (arr||[]).map(v => Number(v) || 0);
  }

  function ensureCtx(el){
    if(!el) return null;
    if(el.getContext) return el.getContext('2d');
    if(typeof el === 'string') el = document.getElementById(el);
    return el && el.getContext ? el.getContext('2d') : null;
  }

  function defaultOptions(type){
    const opts = { responsive: true, maintainAspectRatio: false, plugins:{ legend:{display:false} }, animation:{duration:400} };
    if(type === 'count'){
      opts.scales = { y: { beginAtZero:true, ticks:{ stepSize:1 } } };
    }
    return opts;
  }

  function initOrUpdateLineChart(holder, stateKey, labels, data, opts){
    labels = labels || [];
    data = coerceArray(data);
    opts = Object.assign({}, defaultOptions('count'), opts||{});
    let chart = window[stateKey];
    const ctx = (typeof holder === 'string' ? document.getElementById(holder) : holder);
    if(!ctx) return null;
    const ctx2 = ctx.getContext ? ctx.getContext('2d') : ctx;
    if(chart){
      chart.data.labels = labels;
      chart.data.datasets[0].data = data;
      chart.options = Object.assign(chart.options || {}, opts);
      chart.update('active');
      return chart;
    }
    chart = new Chart(ctx2, {
      type: 'line',
      data: { labels, datasets: [{ label: 'Valeurs', data, borderColor:'#007bff', backgroundColor:'rgba(0,123,255,0.08)', fill:true, tension:0.4, pointRadius:4 }] },
      options: opts
    });
    window[stateKey] = chart;
    return chart;
  }

  function initOrUpdateBarChart(holder, stateKey, labels, data, opts){
    labels = labels || [];
    data = coerceArray(data);
    opts = Object.assign({}, defaultOptions('count'), opts||{});
    let chart = window[stateKey];
    const ctx = (typeof holder === 'string' ? document.getElementById(holder) : holder);
    if(!ctx) return null;
    const ctx2 = ctx.getContext ? ctx.getContext('2d') : ctx;
    if(chart){
      chart.data.labels = labels;
      chart.data.datasets[0].data = data;
      chart.options = Object.assign(chart.options || {}, opts);
      chart.update('active');
      return chart;
    }
    chart = new Chart(ctx2, {
      type: 'bar',
      data: { labels, datasets: [{ label: 'Valeurs', data, backgroundColor: 'rgba(0,123,255,0.6)' }] },
      options: opts
    });
    window[stateKey] = chart;
    return chart;
  }

  function initOrUpdateDoughnut(holder, stateKey, labels, data, opts){
    labels = labels || [];
    data = coerceArray(data);
    opts = Object.assign({}, defaultOptions(), opts||{});
    let chart = window[stateKey];
    const ctx = (typeof holder === 'string' ? document.getElementById(holder) : holder);
    if(!ctx) return null;
    const ctx2 = ctx.getContext ? ctx.getContext('2d') : ctx;
    if(chart){
      chart.data.labels = labels;
      chart.data.datasets[0].data = data;
      if(opts.datasets && opts.datasets[0] && opts.datasets[0].backgroundColor) chart.data.datasets[0].backgroundColor = opts.datasets[0].backgroundColor;
      chart.options = Object.assign(chart.options || {}, opts);
      chart.update('active');
      return chart;
    }
    const dataset = Object.assign({}, (opts.datasets && opts.datasets[0]) || {}, { data });
    chart = new Chart(ctx2, {
      type: 'doughnut',
      data: { labels, datasets: [ dataset ] },
      options: opts
    });
    window[stateKey] = chart;
    return chart;
  }

  function applyYOverrides(chart, overrides){
    if(!chart || !chart.options || !chart.options.scales) return;
    if(overrides && typeof overrides.min !== 'undefined') chart.options.scales.y.min = overrides.min;
    if(overrides && typeof overrides.max !== 'undefined') chart.options.scales.y.max = overrides.max;
    if(overrides && overrides.stepSize) chart.options.scales.y.ticks.stepSize = overrides.stepSize;
    chart.update();
  }

  return {
    initOrUpdateLineChart,
    initOrUpdateBarChart,
    applyYOverrides,
  };
})();
