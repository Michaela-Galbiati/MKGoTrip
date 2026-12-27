"""Build the explicit MK GO! TRIP static page tree."""
from pathlib import Path
from html import escape
import shutil
import json
from travel_data import EXTRA_DESTINATIONS, TRAVEL, SCENARIOS, PHOTOS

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
DESTINATIONS += EXTRA_DESTINATIONS
NAV = (("/", "Início"), ("/destinos/", "Destinos"), ("/roteiros/", "Roteiros"), ("/comparar/", "Comparar"), ("/planejar/", "Planejar"), ("/sobre/", "Sobre"))
HERO_IMG = DESTINATIONS[5][3]

def page(title, body, current):
    nav = "".join(f'<a href="{url}"{" aria-current=\"page\"" if url == current else ""}>{label}</a>' for url, label in NAV)
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
  <link rel="icon" type="image/png" sizes="96x96" href="/favicon.png">
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="MK GO! TRIP — catálogo e planejamento demonstrativo de destinos.">
  <title>{escape(title)} | MK GO! TRIP</title>
  <link rel="stylesheet" href="/css/portfolio.css">
  <script src="/travel-data.js" defer></script>
  <script src="/app.js" defer></script>
</head>
<body>
  <a class="skip-link" href="#conteudo">Pular para o conteúdo</a>
  <header class="header">
    <a href="/" class="brand" aria-label="MK GO! TRIP, início">MK <span>GO!</span> TRIP</a>
    <nav aria-label="Navegação principal">{nav}</nav>
  </header>
  <main id="conteudo" tabindex="-1">{body}</main>
  <footer><div><strong class="footer-brand">MK GO! TRIP</strong><p>Explore. Compare. Planeje.</p></div><div><a href="/destinos/">Destinos</a> · <a href="/planejar/">Seu plano</a> · <a href="/sobre/#creditos-fotos">Créditos de fotos</a><p>Projeto de portfólio · © Michaela Galbiati</p></div></footer>
</body>
</html>
'''

def notice():
    return '<aside class="notice"><strong>Viagens imaginadas, planejamento de verdade.</strong><p>Os roteiros são propostas com lugares reais e os valores são hipóteses editáveis em reais (BRL), não cotação atual. Confirme preços, datas, documentação, clima e acesso diretamente com os operadores antes de viajar. O site não faz reservas nem cobranças.</p></aside>'

def photo_alt(slug):
    return escape(PHOTOS[slug][0]) if slug in PHOTOS else ""

def photo_credit(slug):
    if slug not in PHOTOS:
        return ""
    _, author, license, _, _ = PHOTOS[slug]
    return f'<small class="photo-credit"><a href="/sobre/#foto-{slug}">Foto: {escape(author)} · {escape(license)}</a></small>'

def photo_credits():
    entries = "".join(f'<article id="foto-{slug}" class="credit-entry"><img src="/css/img/{slug}.webp" alt="{photo_alt(slug)}" loading="lazy"><div><h3>{escape(info[0])}</h3><p>Fotografia: {escape(info[1])} · <a href="{escape(info[3])}">Wikimedia Commons</a> · <a href="{escape(info[4])}">{escape(info[2])}</a>. Versão redimensionada e convertida em WebP; enquadramento de apresentação responsivo. A imagem continua sob sua licença original.</p></div></article>' for slug, info in PHOTOS.items())
    return f'<section class="panel photo-credits" id="creditos-fotos"><p class="eyebrow">FOTOGRAFIA DOCUMENTAL</p><h2>Créditos de imagens</h2><p>Seis novas fotografias reais dos destinos, publicadas sob licenças livres ou domínio público. As seis fotos originais em Pexels têm sua procedência nos nomes dos arquivos e no README do projeto.</p>{entries}</section>'

def card(dest):
    slug, name, category, img, subtitle, desc, _ = dest
    return f'''<article class="card" data-category="{category}" data-slug="{slug}">
  <img src="/css/img/{img}" alt="{photo_alt(slug)}" loading="lazy">
  <div class="card-body"><p class="tag">{category.capitalize()} · {escape(TRAVEL[slug]["region"])}</p><h3>{escape(name)}</h3>
  <p>{escape(subtitle)}</p>{photo_credit(slug)}<div class="card-actions"><a class="button" href="/destinos/{slug}/" aria-label="Explorar {escape(name)}">Explorar destino</a>
  <a class="interest" href="/planejar/?destino={slug}" aria-label="Tenho interesse em {escape(name)}">Tenho interesse</a>
  <button type="button" class="secondary favorite" data-favorite="{slug}" aria-pressed="false" aria-label="Selecionar {escape(name)} para comparar">Comparar</button></div></div></article>'''

def intro(kicker, title, text):
    return f'<div class="page-intro"><p class="eyebrow">{kicker}</p><h1>{escape(title)}</h1><p>{escape(text)}</p></div>'

def day_cards(info):
    return "".join(f'<article class="day-card"><span class="eyebrow">DIA BASE {i:02}</span><h3>{escape(day[0])}</h3><dl><dt>Manhã</dt><dd>{escape(day[1])}</dd><dt>Tarde</dt><dd>{escape(day[2])}</dd><dt>Noite</dt><dd>{escape(day[3])}</dd></dl></article>' for i,day in enumerate(info["days"],1))

def scenario_card(scenario):
    slug, title, days, people, rhythm = scenario
    dest = next(d for d in DESTINATIONS if d[0]==slug)
    return f'''<article class="scenario-card"><a class="scenario-photo" href="/destinos/{slug}/"><img src="/css/img/{dest[3]}" alt="{photo_alt(slug)}" loading="lazy"><span>{escape(TRAVEL[slug]["region"])}</span></a><div><p class="eyebrow">{days} dias · {people} {"viajante" if people==1 else "viajantes"}</p><h3>{escape(title)}</h3><p>{escape(dest[1])} · {escape(TRAVEL[slug]["style"])}</p>{photo_credit(slug)}<a href="/planejar/?destino={slug}&amp;dias={days}&amp;pessoas={people}&amp;ritmo={rhythm}&amp;exemplo=1" class="button">Simular roteiro →</a></div></article>'''

def carousel():
    return f'''<section class="section scenario-section"><div class="edition-heading"><div><p class="eyebrow">OITO FORMAS DE VIAJAR</p><h2>Escolha uma história para viver.</h2></div><div class="carousel-controls"><button class="secondary" type="button" data-scroll="-1" aria-controls="scenario-track" aria-label="Cenário anterior">←</button><button class="secondary" type="button" data-scroll="1" aria-controls="scenario-track" aria-label="Próximo cenário">→</button></div></div><div class="scenario-track" id="scenario-track" tabindex="0" aria-label="Cenários de viagem, navegação horizontal">{''.join(map(scenario_card,SCENARIOS))}</div><div class="carousel-foot"><a class="interest" href="/roteiros/">Ver todos os roteiros →</a><span id="scenario-progress" aria-live="polite">1 / 8</span></div></section>'''

def routes():
    return f'''<section class="section">{intro("02 / CENÁRIOS","Roteiros para diferentes viajantes","Oito pontos de partida com duração, viajantes e ritmo sugeridos. Personalize todos os valores antes de decidir.")}<div class="routes-grid">{''.join(map(scenario_card,SCENARIOS))}</div></section>{notice()}'''

def home():
    return f'''<section class="hero">
  <img src="/css/img/{HERO_IMG}" alt="" class="hero__image" fetchpriority="high">
  <div class="hero-shade"></div><div class="hero-inner"><p class="eyebrow">O MUNDO, NO SEU RITMO</p><h1>O mundo é seu próximo destino.</h1>
  <p>Descubra 12 destinos e encontre experiências para seu próximo roteiro. Compare, personalize e simule custos com o seu próprio orçamento.</p>
  <a class="button" href="/destinos/">Explorar destinos <span aria-hidden="true">→</span></a></div>
  <span class="hero-caption">BRASIL · RIO DE JANEIRO</span><div class="hero-stats"><span><b>12</b> destinos</span><span><b>08</b> cenários</span><span><b>01</b> viagem sua</span></div></section>
  <section class="section edition"><div class="edition-heading"><div><p class="eyebrow">O MAPA É SEU</p><h2>Para onde a curiosidade te leva?</h2></div><a class="interest" href="/destinos/">Ver todos os destinos →</a></div>
  <div class="editorial-grid"><a href="/destinos/india/" class="editorial-feature"><img src="/css/img/{DESTINATIONS[0][3]}" alt="" loading="lazy"><div><span>01 / FORA DO BRASIL</span><h3>Índia</h3><p>Cultura em diferentes ritmos →</p></div></a>
  <div class="editorial-side"><a href="/destinos/new-york/" class="editorial-small"><img src="/css/img/{DESTINATIONS[1][3]}" alt="" loading="lazy"><div><span>02 / CIDADE</span><h3>New York</h3><p>Uma metrópole de possibilidades →</p></div></a>
  <a href="/destinos/fernando-de-noronha/" class="editorial-small"><img src="/css/img/{DESTINATIONS[4][3]}" alt="" loading="lazy"><div><span>03 / NATUREZA</span><h3>Fernando de Noronha</h3><p>Natureza como inspiração →</p></div></a></div></div></section>
  {carousel()}
  <section class="planning-band"><div><p class="eyebrow">A PRÓXIMA PARADA</p><h2>Da inspiração ao planejamento.</h2><p>Organize a ideia de viagem antes de tomar decisões. Escolha os seus próprios valores e não perca a sua seleção enquanto navega.</p></div>
  <div class="planning-links"><a href="/comparar/"><span>01</span><div><strong>Compare seus favoritos</strong><p>Até três destinos, lado a lado.</p></div><span aria-hidden="true">→</span></a><a href="/planejar/"><span>02</span><div><strong>Monte seu plano</strong><p>Custos de transporte, hospedagem, alimentação, passeios e reserva.</p></div><span aria-hidden="true">→</span></a></div></section>{notice()}'''

def catalog():
    return f'''<section class="section catalog-section">
  {intro("01 / EXPLORAR", "Encontre seu próximo destino", "Doze destinos no Brasil e no mundo, com roteiros, fontes de turismo e seleção comparável.")}
  <div class="filter"><label for="busca">Buscar destino<input type="search" id="busca" placeholder="Ex.: São Paulo"></label>
  <label for="categoria">Categoria<select id="categoria"><option value="todos">Todas</option><option value="nacional">Nacional</option><option value="internacional">Internacional</option></select></label></div>
  <div class="result-line"><p id="resultado" role="status" aria-live="polite">12 destinos disponíveis.</p><a href="/comparar/" class="secondary">Ver seleção <span>(<span data-favorite-count>0</span>)</span></a></div>
  <div class="cards">{''.join(map(card, DESTINATIONS))}</div><p class="session-note" id="selection-status" role="status" aria-live="polite"></p></section>{notice()}'''

def detail(dest):
    slug, name, category, img, subtitle, desc, ideas = dest
    other = [x for x in DESTINATIONS if x[2] == category and x[0] != slug][:3]
    info = TRAVEL[slug]
    day_items = "".join(f'<li><span>Etapa {i:02}</span><div><h3>{escape(idea)}</h3><p>Inclua no plano conforme seu tempo e confirme a disponibilidade.</p></div></li>' for i, idea in enumerate(ideas, 1))
    return f'''<section class="section detail-section">
  <a class="interest" href="/destinos/">← Voltar aos destinos</a><div class="detail">
  <div class="detail-copy">{intro(category.upper() + " / DESTINO", name, desc)}<p class="tag">{escape(subtitle)}</p>
  <div class="actions"><a class="button" href="/planejar/?destino={slug}">Planejar este destino</a>
  <button type="button" class="secondary favorite" data-favorite="{slug}" aria-label="Selecionar {escape(name)} para comparar" aria-pressed="false">Comparar</button></div>
  <p class="session-note" id="selection-status" role="status" aria-live="polite"></p></div>
  <figure class="detail-photo"><img src="/css/img/{img}" alt="{photo_alt(slug)}" class="detail-image" fetchpriority="high"><figcaption>{photo_credit(slug)}</figcaption></figure></div>
  <div class="panel itinerary"><p class="eyebrow">INSPIRAÇÃO DE ROTEIRO</p><h2>Três experiências para começar</h2><p>Escolha seus lugares preferidos e confirme acesso, horários e deslocamentos.</p>
  <ol class="steps">{day_items}</ol></div>
  <div class="panel itinerary"><p class="eyebrow">GUIA DE CAMPO · {escape(info["region"])}</p><h2>Organize por região</h2><p>Quatro dias-base para adaptar à duração do seu plano. Evite deslocamentos desnecessários e reserve tempo para chegada e retorno.</p><div class="day-cards">{day_cards(info)}</div><p><a class="interest" href="{escape(info["source"])}" target="_blank" rel="noopener noreferrer">Fonte de turismo: {escape(info["sourceName"])} ↗</a></p><a href="/planejar/?destino={slug}&amp;dias={info["nights"]+1}&amp;pessoas=2" class="button">Simular custos deste roteiro →</a></div></section>
  <section class="section"><p class="eyebrow">CONTINUE EXPLORANDO</p><h2>Outros destinos da categoria</h2><div class="cards two">{''.join(map(card, other))}</div></section>{notice()}'''

def compare():
    compare_cards = "".join(f'''<article class="comparison" data-compare="{d[0]}" hidden>
    <img src="/css/img/{d[3]}" alt="{photo_alt(d[0])}" loading="lazy"><div>{photo_credit(d[0])}<p class="tag">{d[2].capitalize()}</p><h2>{escape(d[1])}</h2><p>{escape(d[4])}</p>
    <dl><dt>Estilo</dt><dd>{escape(TRAVEL[d[0]]["style"])}</dd><dt>Duração sugerida</dt><dd>{TRAVEL[d[0]]["nights"]+1} dias</dd><dt>Experiência</dt><dd>{escape(d[6][1])}</dd></dl>
    <a href="/destinos/{d[0]}/" class="interest">Detalhes de {escape(d[1])}</a>
    <button type="button" data-favorite="{d[0]}" class="secondary favorite" aria-label="Remover {escape(d[1])} da comparação" aria-pressed="true">Remover</button></div></article>''' for d in DESTINATIONS)
    return f'''<section class="section compare-section">{intro("02 / COMPARAÇÃO", "Compare os destinos escolhidos", "Selecione até três destinos para visualizar regiões, estilos, duração sugerida e experiências lado a lado.")}
    <fieldset class="picker"><legend>Destinos para comparar</legend>{''.join(f'<label><input type="checkbox" data-compare-select="{d[0]}">{escape(d[1])}</label>' for d in DESTINATIONS)}</fieldset>
    <p id="selection-status" role="status" aria-live="polite"></p><p class="result-line">Selecionados: <strong><span data-favorite-count>0</span> de 3</strong></p>
    <div class="empty panel" id="compare-empty"><h2>Nenhum destino selecionado</h2><p>Marque opções aqui ou volte ao catálogo para comparar.</p><a href="/destinos/" class="button">Explorar catálogo</a></div>
    <div class="compare-grid">{compare_cards}</div><p><a class="interest" href="/planejar/">Ir para o planejamento →</a></p></section>{notice()}'''

def planner():
    opts = "".join(f'<option value="{d[0]}">{escape(d[1])}</option>' for d in DESTINATIONS)
    cost_fields = (("passagem","Ida e volta / pessoa"),("hospedagem","Hospedagem / quarto / noite"),("alimentacao","Alimentação / pessoa / dia"),("transporte","Transporte local / pessoa / dia"),("passeios","Passeios e ingressos / pessoa / dia"),("extras","Extras, taxas e seguro / grupo"))
    cost_markup = "".join(f'<label for="{id}">{label} (R$)<input id="{id}" type="number" value="0" min="0" max="1000000" step="0.01" required inputmode="decimal"></label>' for id,label in cost_fields)
    return f'''<section class="section planner-section">{intro("03 / SIMULAÇÃO", "Seu plano de viagem", "Escolha um destino e simule o roteiro, a divisão das despesas e a margem de segurança. Edite os valores com suas cotações em reais (BRL). Nenhuma reserva será feita.")}
    <div class="planner"><form id="interesse"><p class="eyebrow">01 / PERSONALIZE</p><h2>Os detalhes da sua viagem</h2>
    <label for="destino">Destino<select id="destino" required><option value="">Selecione um destino</option>{opts}</select></label>
    <div class="field-grid"><label for="dias">Duração em dias<input id="dias" type="number" min="1" max="30" step="1" required value="5"></label><label for="pessoas">Viajantes<input id="pessoas" type="number" min="1" max="12" step="1" required value="1"></label><label for="quartos">Quartos<input id="quartos" type="number" min="1" max="12" step="1" required value="1"></label><label for="ritmo">Ritmo<select id="ritmo"><option value="tranquilo">Tranquilo</option><option value="equilibrado" selected>Equilibrado</option><option value="intenso">Intenso</option></select></label></div>
    <label for="budget">Orçamento total pessoal (R$)<input id="budget" type="number" min="0" max="1000000" step="0.01" required value="0" aria-describedby="budget-help"></label>
    <p id="budget-help" class="muted">Limite total do grupo. Use 0 se não tiver definido.</p>
    <div class="form-section"><p class="eyebrow">02 / DESPESAS</p><h3>Monte seu orçamento por categoria</h3><p class="muted">Preencha suas cotações ou teste hipóteses. Os exemplos não são preços pesquisados nem incluem disponibilidade. Você pode alterar tudo.</p><div class="example-controls"><label for="perfil">Perfil do exemplo<select id="perfil"><option value="economico">Econômico</option><option value="conforto" selected>Conforto</option><option value="premium">Premium</option></select></label><button class="secondary" type="button" id="apply-example">Carregar exemplo de custos</button></div><p id="example-status" class="muted" role="status"></p><div class="field-grid">{cost_markup}<label for="reserva">Margem para imprevistos (%)<input id="reserva" type="number" min="0" max="50" step="1" value="10" required></label></div></div>
    <button class="button" type="submit">Simular interesse e plano</button><button class="secondary" type="reset">Limpar plano</button>
    <p id="mensagem" role="status" aria-live="polite"></p></form>
    <div class="plan-result" aria-live="polite"><p class="eyebrow">SEU RESUMO</p><h2 id="plan-title">Ainda sem plano</h2><dl><dt>Duração</dt><dd id="plan-days">—</dd><dt>Orçamento diário pelo seu limite</dt><dd id="plan-daily">—</dd><dt>Ritmo selecionado</dt><dd id="plan-rhythm">—</dd></dl>
    <div class="estimate"><span class="eyebrow">TOTAL ESTIMADO · BRL</span><strong id="cost-total">—</strong><p id="cost-per-person">Preencha os custos para calcular.</p><p id="cost-status" role="status"></p></div><dl id="cost-breakdown" class="cost-breakdown"></dl>
    <h3>Roteiro por dia</h3><ol id="plan-stages"><li>Escolha um destino e simule seu plano.</li></ol><p class="muted" id="plan-source">Sugestões ilustrativas; verifique horários, deslocamentos e acesso antes de viajar.</p><button type="button" class="secondary" id="export-plan" disabled>Baixar plano (.txt)</button><p class="muted">A divisão é calculada a partir dos valores informados. Não é cotação de viagem, tarifa garantida ou reserva.</p></div></div></section>{notice()}'''

def about():
    return f'''<section class="section about-section">{intro("04 / SOBRE", "Viagens que começam com ideias", "MK GO! TRIP é um protótipo independente de portfólio de Michaela Galbiati.")}
    <div class="path-grid"><article class="path-card"><span>EXPLORAÇÃO</span><h2>Catálogo</h2><p>Doze destinos, busca que ignora acentos e filtros por categoria.</p></article>
    <article class="path-card"><span>COMPARAÇÃO</span><h2>Escolhas</h2><p>Uma seleção de até três destinos permanece nesta aba enquanto você navega.</p></article>
    <article class="path-card"><span>PLANEJAMENTO</span><h2>Simulação</h2><p>Simule despesas detalhadas, quantidade de viajantes, margem para imprevistos e roteiro por dia. Sem cadastro ou reservas.</p></article></div>
    <div class="panel"><h2>Privacidade por design</h2><p>A seleção e os valores de exemplo ficam apenas no armazenamento da aba (sessionStorage), sem envio à rede; é possível apagar o plano e a comparação a qualquer momento. Nenhum nome, e-mail ou dado de pagamento é solicitado.</p><button id="clear-session" type="button" class="secondary">Limpar seleção e plano</button><p id="clear-status" role="status" aria-live="polite"></p></div>
    {photo_credits()}<a href="/destinos/" class="button">Explorar destinos</a></section>{notice()}'''

PAGES = {
    "index.html": page("Explore novos destinos", home(), "/"),
    "destinos/index.html": page("Destinos", catalog(), "/destinos/"),
    "roteiros/index.html": page("Roteiros", routes(), "/roteiros/"),
    "comparar/index.html": page("Comparar", compare(), "/comparar/"),
    "planejar/index.html": page("Planejar", planner(), "/planejar/"),
    "sobre/index.html": page("Sobre", about(), "/sobre/"),
}
for d in DESTINATIONS:
    PAGES[f"destinos/{d[0]}/index.html"] = page(d[1], detail(d), "/destinos/")

ASSETS = {"favicon.png", "LICENSE", "app.js", "css/portfolio.css"} | {f"css/img/{d[3]}" for d in DESTINATIONS}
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
(OUT / "travel-data.js").write_text("window.MKTRIP = " + json.dumps({d[0]: {"name": d[1], **TRAVEL[d[0]]} for d in DESTINATIONS}, ensure_ascii=False) + ";\n", encoding="utf-8")
files = sorted(f for f in OUT.rglob("*") if f.is_file())
print(f"Built {len(PAGES)} pages, {len(files)} files ({sum(f.stat().st_size for f in files):,} bytes) in {OUT}")
