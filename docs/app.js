/* incidentes-anpd-dados — dashboard (docs/app.js).
   Frame-buster (baseline A7/A39): o GitHub Pages não permite header de
   segurança, então a proteção contra framing é este script — a meta CSP
   nunca carrega frame-ancestors (diretiva válida só por header). */
if (window.top !== window.self) { window.top.location = window.self.location; }

(function () {
  "use strict";
  var D = window.INCIDENTES_ANPD;
  if (!D) {
    document.getElementById("carregando-inicial")?.remove();
    var aviso = document.createElement("p");
    aviso.setAttribute("role", "alert");
    aviso.textContent = "Erro ao carregar os dados do dashboard. Recarregue a página; se persistir, os dados publicados estão indisponíveis.";
    document.querySelector("main")?.prepend(aviso);
    return;
  }

  var ARDOSIA = "#111827", MAGENTA = "#BE185D", AZUL = "#0369A1",
      CINZA = "#6B7280", CLARO = "#E5E7EB";

  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  }
  function num(v) { var n = Number(v); return Number.isFinite(n) ? n : 0; }
  function brl(v) {
    return "R$ " + Number(v).toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }
  function fmt(n) { return Number(n).toLocaleString("pt-BR"); }
  function pct(v) { return Number(v).toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
  function dataBr(iso) { var p = String(iso).split("-"); return p.length === 3 ? p[2] + "/" + p[1] + "/" + p[0] : iso; }

  /* ---------- KPIs ---------- */
  document.getElementById("kpi-total").textContent = fmt(D.total_anos_fechados_2021_2025);
  document.getElementById("kpi-cresc").textContent = "+" + pct(D.crescimento_2021_2025_pct) + "%";
  document.getElementById("kpi-2026").textContent = fmt(D.jan_set_2026);
  document.getElementById("kpi-janset").textContent = "+" + pct(D.crescimento_jan_set_2026_pct) + "%";
  document.getElementById("kpi-decisoes").textContent = D.decisoes_total;
  document.getElementById("kpi-multas").textContent = brl(D.multas_total_brl);
  document.getElementById("cagr").textContent = pct(D.cagr_2021_2025_pct);
  document.getElementById("versao").textContent = "dataset v" + D.versao_dataset;
  document.getElementById("gerado").textContent = "gerado em " + dataBr(D.gerado_em);

  /* ---------- Abas ---------- */
  var tabs = document.querySelectorAll(".tab");
  tabs.forEach(function (tab) {
    tab.addEventListener("click", function () {
      tabs.forEach(function (t) { t.classList.remove("ativa"); });
      document.querySelectorAll(".aba").forEach(function (a) { a.classList.remove("ativa"); });
      tab.classList.add("ativa");
      document.getElementById("aba-" + tab.dataset.aba).classList.add("ativa");
    });
  });

  /* ---------- Gráfico de barras da série ---------- */
  function graficoSerie(serie) {
    var W = 720, H = 320, ml = 56, mr = 16, mt = 14, mb = 44;
    var pw = W - ml - mr, ph = H - mt - mb;
    var max = Math.max.apply(null, serie.map(function (r) { return r.comunicados; })) || 1;
    var slot = pw / serie.length, bw = Math.min(56, slot * 0.62);
    var out = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Comunicados por ano">'];
    for (var i = 0; i <= 4; i++) {
      var y = mt + ph - (ph * i / 4);
      out.push('<line x1="' + ml + '" y1="' + y.toFixed(1) + '" x2="' + (W - mr) + '" y2="' + y.toFixed(1) + '" stroke="' + CLARO + '"/>'
        + '<text x="' + (ml - 8) + '" y="' + (y + 4).toFixed(1) + '" text-anchor="end" font-size="11" fill="' + CINZA + '">' + Math.round(max * i / 4) + '</text>');
    }
    serie.forEach(function (item, idx) {
      var h = ph * item.comunicados / max;
      var x = ml + slot * idx + (slot - bw) / 2, y = mt + ph - h;
      var parcial = item.periodo === "jan-set";
      out.push('<rect x="' + x.toFixed(1) + '" y="' + y.toFixed(1) + '" width="' + bw.toFixed(1) + '" height="' + h.toFixed(1) + '" rx="4" fill="' + (parcial ? MAGENTA : AZUL) + '">'
        + '<title>' + item.comunicados + ' comunicados em ' + item.ano + (parcial ? ' (parcial jan a set)' : '') + '</title></rect>'
        + '<text x="' + (x + bw / 2).toFixed(1) + '" y="' + (y - 6).toFixed(1) + '" text-anchor="middle" font-size="12" font-weight="700" fill="' + ARDOSIA + '">' + item.comunicados + '</text>'
        + '<text x="' + (x + bw / 2).toFixed(1) + '" y="' + (mt + ph + 20) + '" text-anchor="middle" font-size="12" fill="' + ARDOSIA + '">' + item.ano + (parcial ? '*' : '') + '</text>');
    });
    out.push('</svg>');
    return out.join("");
  }

  function renderSerie() {
    var incluir = document.getElementById("incluir-2026").checked;
    var ordem = document.getElementById("ordenar").value;
    var serie = D.serie_anual.filter(function (r) { return incluir || r.ano !== 2026; });
    if (ordem === "valor") { serie = serie.slice().sort(function (a, b) { return b.comunicados - a.comunicados; }); }
    document.getElementById("grafico-serie").innerHTML = graficoSerie(serie);
    var corpo = document.querySelector("#tabela-serie tbody");
    var html = "";
    // Crescimento sempre vs o ano anterior no tempo, mesmo com a tabela
    // ordenada por volume — o "anterior" da linha não é a linha de cima.
    var cronologica = D.serie_anual.filter(function (r) { return incluir || r.ano !== 2026; });
    var crescimentoPorAno = {};
    cronologica.forEach(function (r, idx) {
      crescimentoPorAno[r.ano] = idx === 0 ? "-" : "+" + ((r.comunicados / cronologica[idx - 1].comunicados - 1) * 100).toFixed(2).replace(".", ",") + "%";
    });
    serie.forEach(function (r) {
      var cresc = crescimentoPorAno[r.ano];
      html += "<tr><td>" + num(r.ano) + "</td><td>" + fmt(r.comunicados) + "</td><td>" + esc(r.periodo) + "</td><td>" + cresc + "</td></tr>";
    });
    corpo.innerHTML = html;
  }
  document.getElementById("incluir-2026").addEventListener("change", renderSerie);
  document.getElementById("ordenar").addEventListener("change", renderSerie);
  renderSerie();

  /* ---------- Donut: decisões por tipo de agente ---------- */
  function graficoDonut() {
    var W = 340, H = 220, cx = 110, cy = 110, r = 72;
    var partes = [["Órgãos públicos", D.decisoes_publicas, MAGENTA], ["Empresas privadas", D.decisoes_privadas, AZUL]];
    var total = D.decisoes_total, ang = -90;
    var out = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Decisões por tipo de agente">'];
    partes.forEach(function (p) {
      var fracao = p[1] / total;
      var a0 = ang * Math.PI / 180, a1 = (ang + 360 * fracao) * Math.PI / 180;
      var x0 = cx + r * Math.cos(a0), y0 = cy + r * Math.sin(a0);
      var x1 = cx + r * Math.cos(a1), y1 = cy + r * Math.sin(a1);
      out.push('<path d="M ' + cx + ' ' + cy + ' L ' + x0.toFixed(1) + ' ' + y0.toFixed(1)
        + ' A ' + r + ' ' + r + ' 0 ' + (fracao > 0.5 ? 1 : 0) + ' 1 ' + x1.toFixed(1) + ' ' + y1.toFixed(1) + ' Z" fill="' + p[2] + '">'
        + '<title>' + esc(p[0]) + ': ' + p[1] + ' (' + (fracao * 100).toFixed(1).replace('.', ',') + '%)</title></path>');
      ang += 360 * fracao;
    });
    out.push('<circle cx="' + cx + '" cy="' + cy + '" r="40" fill="#FFFFFF"/>'
      + '<text x="' + cx + '" y="' + (cy - 2) + '" text-anchor="middle" font-size="20" font-weight="800" fill="' + ARDOSIA + '">' + total + '</text>'
      + '<text x="' + cx + '" y="' + (cy + 16) + '" text-anchor="middle" font-size="11" fill="' + CINZA + '">decisões</text>');
    partes.forEach(function (p, i) {
      var y = cy - 24 + i * 24, lx = cx + r + 24;
      out.push('<rect x="' + lx + '" y="' + (y - 9) + '" width="12" height="12" rx="3" fill="' + p[2] + '"/>'
        + '<text x="' + (lx + 18) + '" y="' + (y + 2) + '" font-size="12" fill="' + ARDOSIA + '">' + esc(p[0]) + ', ' + p[1] + '</text>');
    });
    out.push('</svg>');
    return out.join("");
  }
  document.getElementById("grafico-donut").innerHTML = graficoDonut();

  /* ---------- Barras horizontais: artigos ---------- */
  function graficoArtigos() {
    var itens = D.artigos_mais_sancionados;
    var W = 420, H = 240, ml = 250, mr = 40, mt = 14;
    var lh = (H - mt - 16) / itens.length, bh = Math.min(26, lh * 0.55);
    var max = Math.max.apply(null, itens.map(function (r) { return r.decisoes; })) || 1;
    var pw = W - ml - mr;
    var out = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Artigos mais sancionados">'];
    itens.forEach(function (item, i) {
      var y = mt + lh * i + (lh - bh) / 2, w = pw * item.decisoes / max;
      var cor = i === 0 ? MAGENTA : (i % 2 ? AZUL : "#4B5563");
      out.push('<text x="' + (ml - 8) + '" y="' + (y + bh / 2 + 4).toFixed(1) + '" text-anchor="end" font-size="11" fill="' + ARDOSIA + '">' + esc(item.artigo) + '</text>'
        + '<rect x="' + ml + '" y="' + y.toFixed(1) + '" width="' + Math.max(w, 2).toFixed(1) + '" height="' + bh.toFixed(1) + '" rx="4" fill="' + cor + '"><title>' + item.decisoes + ' decisões</title></rect>'
        + '<text x="' + (ml + w + 8).toFixed(1) + '" y="' + (y + bh / 2 + 4).toFixed(1) + '" font-size="12" font-weight="700" fill="' + ARDOSIA + '">' + item.decisoes + '</text>');
    });
    out.push('</svg>');
    return out.join("");
  }
  document.getElementById("grafico-artigos").innerHTML = graficoArtigos();

  /* ---------- Tabelas ---------- */
  function renderDecisoes() {
    var tipo = document.getElementById("filtro-tipo").value;
    var inc = document.getElementById("filtro-incidente").value;
    var corpo = document.querySelector("#tabela-decisoes tbody");
    var html = "";
    D.decisoes.filter(function (d) {
      return (tipo === "todos" || d.tipo_agente === tipo) && (inc === "todos" || d.nasceu_de_incidente === inc);
    }).forEach(function (d) {
      html += "<tr><td>" + esc(d.agente) + "</td><td>" + esc(d.data_decisao) + "</td><td>" + esc(d.tipo_agente) + "</td>"
        + "<td>" + esc(d.infracoes) + "</td><td>" + esc(d.sancao) + "</td><td>"
        + (parseFloat(d.multa_brl) > 0 ? brl(d.multa_brl) : "-") + "</td></tr>";
    });
    corpo.innerHTML = html || '<tr><td colspan="6">Nenhuma decisão com esses filtros.</td></tr>';
  }
  document.getElementById("filtro-tipo").addEventListener("change", renderDecisoes);
  document.getElementById("filtro-incidente").addEventListener("change", renderDecisoes);
  renderDecisoes();

  document.querySelector("#tabela-medidas tbody").innerHTML = D.medidas_preventivas.map(function (m) {
    return "<tr><td>" + esc(m.alvo) + "</td><td>" + esc(m.data_medida) + "</td><td>" + esc(m.medida) + "</td></tr>";
  }).join("");

  document.querySelector("#tabela-requerimentos tbody").innerHTML = D.requerimentos.map(function (r) {
    return "<tr><td>" + esc(r.periodo) + "</td><td>" + fmt(r.requerimentos) + "</td></tr>";
  }).join("");

  document.querySelector("#tabela-averificar tbody").innerHTML = D.a_verificar.map(function (v) {
    return "<tr><td>" + esc(v.item) + "</td><td>" + esc(v.alegacao) + "</td><td>" + esc(v.status) + "</td><td>" + esc(v.observacao) + "</td></tr>";
  }).join("");
  document.getElementById("carregando-inicial")?.remove();
})();
