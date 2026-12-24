"""Build the explicit MK GO! TRIP static page tree."""
from pathlib import Path
from html import escape
import shutil

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist"
DESTINATIONS = (
    ("india", "Índia", "internacional", "pexels-jeswin-thomas-1007426.jpg", "Cultura em diferentes ritmos", "Um cenário para explorar a riqueza cultural e a arquitetura; escolha experiências que combinem com seu estilo.", ("Arquitetura e patrimônio", "Sabores e cultura", "Pausa para organizar o percurso")),
    ("new-york", "New York", "internacional", "pexels-roberto-vivancos-2190283.jpg", "Uma metrópole de possibilidades", "Inspire-se por ruas, espaços culturais e paisagens urbanas; planeje com tempo para escolher suas próprias paradas.", ("Passeio urbano e fotografia", "Experiência cultural", "Exploração de bairros")),
    ("londres", "Londres", "internacional", "pexels-dominika-gregušová-672532.jpg", "História e cultura urbana", "Um destino de inspiração para quem gosta de arquitetura, cultura e diferentes estilos de passeio.", ("Arquitetura histórica", "Espaços culturais", "Caminhada e tempo livre")),
    ("sao-paulo", "São Paulo", "nacional", "pexels-kaique-rocha-97906.jpg", "A energia da vida urbana", "Para quem quer combinar a experiência de uma cidade brasileira com arte, gastronomia e novas descobertas.", ("Passeio cultural", "Exploração gastronômica", "Pausa em espaços públicos")),
    ("fernando-de-noronha", "Fernando de Noronha", "nacional", "pexels-flo-dahm-1139040.jpg", "Natureza como inspiração", "Um cenário para planejar momentos ao ar livre, fotografia e contemplação, sempre consultando os requisitos reais antes de viajar.", ("Inspiração de paisagens naturais", "Tempo reservado à contemplação", "Dia flexível de descanso")),
    ("rio-de-janeiro", "Rio de Janeiro", "nacional", "pexels-florencia-potter-351283.jpg", "Entre natureza e cidade", "Um destino para imaginar a combinação de paisagens, cultura urbana e passeios com diferentes ritmos.", ("Exploração urbana", "Inspiração de paisagens", "Tempo livre de cultura")),
)
NAV = (("/", "Início"), ("/destinos/", "Destinos"), ("/comparar/", "Comparar"), ("/planejar/", "Planejar"), ("/sobre/", "Sobre"))
HERO_IMG = DESTINATIONS[-1][3]

def page(title, body, current):
    nav = "".join(f'<a href="{url}"{" aria-current=\"page\"" if url == current else ""}>{label}</a>' for url, label in NAV)
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="MK GO! TRIP — catálogo e planejamento demonstrativo de destinos.">
  <title>{escape(title)} | MK GO! TRIP</title>
  <link rel="stylesheet" href="/css/portfolio.css">
  <script src="/app.js" defer></script>
</head>
<body>
  <a class="skip-link" href="#conteudo">Pular para o conteúdo</a>
  <header class="header">
    <a href="/" class="brand" aria-label="MK GO! TRIP, início">MK <span>GO!</span> TRIP</a>
    <nav aria-label="Navegação principal">{nav}</nav>
  </header>
  <main id="conteudo" tabindex="-1">{body}</main>
  <footer><span>MK GO! TRIP · Projeto de portfólio</span><span>© Michaela Galbiati</span></footer>
</body>
</html>
'''

def notice():
    return '<aside class="notice"><strong>Viagens imaginadas, planejamento de verdade.</strong><p>Este é um protótipo educacional. Não fornece preços atuais, disponibilidades, reservas, exigências de viagem ou recomendações oficiais. Confira fontes responsáveis antes de organizar uma viagem real.</p></aside>'

def card(dest):
    slug, name, category, img, subtitle, desc, _ = dest
    return f'''<article class="card" data-category="{category}" data-slug="{slug}">
  <img src="/css/img/{img}" alt="" loading="lazy">
  <div class="card-body"><p class="tag">{category.capitalize()}</p><h3>{escape(name)}</h3>
  <p>{escape(subtitle)}</p><div class="card-actions"><a class="button" href="/destinos/{slug}/" aria-label="Explorar {escape(name)}">Explorar destino</a>
  <a class="interest" href="/planejar/?destino={slug}" aria-label="Tenho interesse em {escape(name)}">Tenho interesse</a>
  <button type="button" class="secondary favorite" data-favorite="{slug}" aria-pressed="false" aria-label="Selecionar {escape(name)} para comparar">Comparar</button></div></div></article>'''

def intro(kicker, title, text):
    return f'<div class="page-intro"><p class="eyebrow">{kicker}</p><h1>{escape(title)}</h1><p>{escape(text)}</p></div>'

def home():
    return f'''<section class="hero">
  <div><p class="eyebrow">MK GO! TRIP / EXPLORE</p><h1>O mundo é seu próximo destino.</h1>
  <p>Descubra seis cenários, compare ideias e construa um plano de viagem de acordo com o seu ritmo.</p>
  <a class="button" href="/destinos/">Explorar destinos <span aria-hidden="true">→</span></a></div>
  <img src="/css/img/{HERO_IMG}" alt="" class="hero__image" fetchpriority="high"></section>
  <section class="section"><p class="eyebrow">COMECE A EXPLORAR</p><h2>Da inspiração ao planejamento.</h2>
  <div class="path-grid"><a class="path-card" href="/destinos/"><span>01 / EXPLORAR</span><h3>Catálogo de destinos</h3><p>Filtre opções nacionais e internacionais e abra uma página para cada lugar.</p></a>
  <a class="path-card" href="/comparar/"><span>02 / COMPARAR</span><h3>Compare sua seleção</h3><p>Salve até três destinos nesta sessão para comparar ideias e estilos.</p></a>
  <a class="path-card" href="/planejar/"><span>03 / PLANEJAR</span><h3>Monte um plano</h3><p>Escolha duração, orçamento próprio e ritmo de viagem.</p></a></div></section>{notice()}'''

def catalog():
    return f'''<section class="section">
  {intro("01 / EXPLORAR", "Encontre seu próximo destino", "Seis destinos do projeto original, com páginas de inspiração e seleção comparável.")}
  <div class="filter"><label for="busca">Buscar destino<input type="search" id="busca" placeholder="Ex.: São Paulo"></label>
  <label for="categoria">Categoria<select id="categoria"><option value="todos">Todas</option><option value="nacional">Nacional</option><option value="internacional">Internacional</option></select></label></div>
  <div class="result-line"><p id="resultado" role="status" aria-live="polite">6 destinos disponíveis.</p><a href="/comparar/" class="secondary">Ver seleção (<span data-favorite-count>0</span>)</a></div>
  <div class="cards">{''.join(map(card, DESTINATIONS))}</div><p class="session-note" id="selection-status" role="status" aria-live="polite"></p></section>{notice()}'''

def detail(dest):
    slug, name, category, img, subtitle, desc, ideas = dest
    other = [x for x in DESTINATIONS if x[2] == category and x[0] != slug]
    day_items = "".join(f'<li><span>Etapa {i:02}</span><div><h3>{escape(idea)}</h3><p>Reserve flexibilidade para pesquisar e escolher experiências compatíveis com suas preferências.</p></div></li>' for i, idea in enumerate(ideas, 1))
    return f'''<section class="section">
  <a class="interest" href="/destinos/">← Voltar aos destinos</a><div class="detail">
  <div>{intro(category.upper() + " / DESTINO", name, desc)}<p class="tag">{escape(subtitle)}</p>
  <div class="actions"><a class="button" href="/planejar/?destino={slug}">Planejar este destino</a>
  <button type="button" class="secondary favorite" data-favorite="{slug}" aria-label="Selecionar {escape(name)} para comparar" aria-pressed="false">Comparar</button></div>
  <p class="session-note" id="selection-status" role="status" aria-live="polite"></p></div>
  <img src="/css/img/{img}" alt="" class="detail-image" fetchpriority="high"></div>
  <div class="panel"><p class="eyebrow">INSPIRAÇÃO DE ROTEIRO</p><h2>Três etapas para imaginar sua viagem</h2><p>Ideias genéricas e ilustrativas de organização, não um itinerário pronto ou confirmação de acesso.</p>
  <ol class="steps">{day_items}</ol></div></section>
  <section class="section"><p class="eyebrow">CONTINUE EXPLORANDO</p><h2>Outros destinos da categoria</h2><div class="cards two">{''.join(map(card, other))}</div></section>{notice()}'''

def compare():
    compare_cards = "".join(f'''<article class="comparison" data-compare="{d[0]}" hidden>
    <img src="/css/img/{d[3]}" alt="" loading="lazy"><div><p class="tag">{d[2].capitalize()}</p><h2>{escape(d[1])}</h2><p>{escape(d[4])}</p>
    <dl><dt>Estilo de inspiração</dt><dd>{escape(d[6][0])}</dd><dt>Explorar também</dt><dd>{escape(d[6][1])}</dd></dl>
    <a href="/destinos/{d[0]}/" class="interest">Detalhes de {escape(d[1])}</a>
    <button type="button" data-favorite="{d[0]}" class="secondary favorite" aria-label="Remover {escape(d[1])} da comparação" aria-pressed="true">Remover</button></div></article>''' for d in DESTINATIONS)
    return f'''<section class="section">{intro("02 / COMPARAÇÃO", "Compare os destinos escolhidos", "Selecione até três destinos para visualizar categoria e inspirações de roteiro lado a lado.")}
    <fieldset class="picker"><legend>Destinos para comparar</legend>{''.join(f'<label><input type="checkbox" data-compare-select="{d[0]}">{escape(d[1])}</label>' for d in DESTINATIONS)}</fieldset>
    <p id="selection-status" role="status" aria-live="polite"></p><p class="result-line">Selecionados: <strong><span data-favorite-count>0</span> de 3</strong></p>
    <div class="empty panel" id="compare-empty"><h2>Nenhum destino selecionado</h2><p>Marque opções aqui ou volte ao catálogo para comparar.</p><a href="/destinos/" class="button">Explorar catálogo</a></div>
    <div class="compare-grid">{compare_cards}</div><p><a class="interest" href="/planejar/">Ir para o planejamento →</a></p></section>{notice()}'''

def planner():
    opts = "".join(f'<option value="{d[0]}">{escape(d[1])}</option>' for d in DESTINATIONS)
    return f'''<section class="section">{intro("03 / SIMULAÇÃO", "Seu plano de viagem", "Crie uma simulação pessoal com valores escolhidos por você. Nada será enviado ou reservado.")}
    <div class="planner"><form id="interesse">
    <label for="destino">Destino<select id="destino" required><option value="">Selecione um destino</option>{opts}</select></label>
    <label for="dias">Duração em dias<input id="dias" type="number" min="1" max="30" step="1" required value="5"></label>
    <label for="ritmo">Ritmo<select id="ritmo"><option value="tranquilo">Tranquilo</option><option value="equilibrado" selected>Equilibrado</option><option value="intenso">Intenso</option></select></label>
    <label for="budget">Orçamento total pessoal (R$)<input id="budget" type="number" min="0" max="1000000" step="0.01" required value="0" aria-describedby="budget-help"></label>
    <p id="budget-help" class="muted">Informe seu próprio limite, não um preço de viagem. Use 0 se ainda não decidiu.</p>
    <button class="button" type="submit">Simular interesse e plano</button><button class="secondary" type="reset">Limpar plano</button>
    <p id="mensagem" role="status" aria-live="polite"></p></form>
    <div class="plan-result" aria-live="polite"><p class="eyebrow">SEU RESUMO</p><h2 id="plan-title">Ainda sem plano</h2><dl><dt>Duração</dt><dd id="plan-days">—</dd><dt>Orçamento diário estimado pelo seu limite</dt><dd id="plan-daily">—</dd><dt>Ritmo selecionado</dt><dd id="plan-rhythm">—</dd></dl>
    <h3>Etapas de organização</h3><ol id="plan-stages"><li>Escolha um destino e simule seu plano.</li></ol><p class="muted">A divisão do orçamento é só matemática ilustrativa, não uma previsão de despesas reais.</p></div></div></section>{notice()}'''

def about():
    return f'''<section class="section">{intro("04 / SOBRE", "Viagens que começam com ideias", "MK GO! TRIP é um protótipo independente de portfólio de Michaela Galbiati.")}
    <div class="path-grid"><article class="path-card"><span>EXPLORAÇÃO</span><h2>Catálogo</h2><p>Seis destinos, busca que ignora acentos e filtros por categoria.</p></article>
    <article class="path-card"><span>COMPARAÇÃO</span><h2>Escolhas</h2><p>Uma seleção de até três destinos permanece nesta aba enquanto você navega.</p></article>
    <article class="path-card"><span>PLANEJAMENTO</span><h2>Simulação</h2><p>Orçamento, duração e ritmo definidos por você. Sem cadastro, coleta ou reservas.</p></article></div>
    <div class="panel"><h2>Privacidade por design</h2><p>A seleção e os valores de exemplo ficam apenas no armazenamento da aba (sessionStorage), sem envio à rede; é possível apagar o plano e a comparação a qualquer momento. Nenhum nome, e-mail ou dado de pagamento é solicitado.</p><button id="clear-session" type="button" class="secondary">Limpar seleção e plano</button><p id="clear-status" role="status" aria-live="polite"></p></div>
    <a href="/destinos/" class="button">Explorar destinos</a></section>{notice()}'''

PAGES = {
    "index.html": page("Explore novos destinos", home(), "/"),
    "destinos/index.html": page("Destinos", catalog(), "/destinos/"),
    "comparar/index.html": page("Comparar", compare(), "/comparar/"),
    "planejar/index.html": page("Planejar", planner(), "/planejar/"),
    "sobre/index.html": page("Sobre", about(), "/sobre/"),
}
for d in DESTINATIONS:
    PAGES[f"destinos/{d[0]}/index.html"] = page(d[1], detail(d), "/destinos/")

ASSETS = {"LICENSE", "app.js", "css/portfolio.css"} | {f"css/img/{d[3]}" for d in DESTINATIONS}
if OUT.exists():
    shutil.rmtree(OUT)
for filename, content in PAGES.items():
    dest = OUT / filename
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(content, encoding="utf-8")
for filename in sorted(ASSETS):
    dest = OUT / filename
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / filename, dest)
files = sorted(f for f in OUT.rglob("*") if f.is_file())
print(f"Built {len(PAGES)} pages, {len(files)} files ({sum(f.stat().st_size for f in files):,} bytes) in {OUT}")
