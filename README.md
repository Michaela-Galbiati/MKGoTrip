# MK GO! TRIP

Projeto de portfólio de Michaela Galbiati: experiência de inspiração e planejamento de viagens em HTML, CSS e JavaScript sem dependências de execução. A versão atual amplia o catálogo anterior para 18 páginas HTML reais, geradas no build estático, com navegação própria e URLs diretas.

## Identidade visual

Guia de viagem editorial com fotografia em destaque, tipografia serifada, paleta azul-marinho e terracota, coleção visual de destinos e planejador inspirado em um bilhete de viagem. A identidade visual mantém a paleta e os ativos locais originais, com novas fotografias de viagem, transições, carrossel horizontal acessível e respeito à preferência de movimento reduzido.

## Funcionalidades

- Doze destinos nacionais e internacionais, com catálogo pesquisável sem distinção de acentos e filtros combináveis.
- Páginas de detalhes de cada destino, ideias de roteiro ilustrativas, seleções e navegação entre destinos da mesma categoria.
- Comparação de até três destinos em paralelo, com seleção compartilhada durante a navegação.
- Planejador local com destino, duração, número de viajantes e quartos, ritmo, orçamento, despesas por categoria, reserva em percentual, total por pessoa e por dia, roteiro com manhã/tarde/noite e download TXT.
- Simulação de interesse sem envio, formulário validado, estado de sessão na mesma aba e botão de limpeza.
- Navegação por teclado, foco visível, HTML semântico, páginas responsivas e links diretos.

O protótipo não oferece preços atuais, reservas, venda, pagamentos, exigências de viagem, cadastro, análise médica ou acesso confirmado a atrações. Os locais são reais; horários e acesso devem ser confirmados. Os custos predefinidos são hipóteses editáveis em BRL, não preços pesquisados ou ofertas. São usados apenas dados de planejamento não pessoais, guardados em sessionStorage e passíveis de limpeza na página Sobre. Não há transmissão de dados, API ou analytics.

## Executar

Requer Python 3.12 (mesma versão do CI). Não é necessário instalar dependências JavaScript.

```bash
python3 scripts/build.py
python3 -m http.server 8000 --directory dist
```

Abra http://localhost:8000.

## Páginas

- `/` — início e visão geral.
- `/destinos/` — catálogo com busca e filtros.
- `/destinos/{india,new-york,londres,sao-paulo,fernando-de-noronha,rio-de-janeiro}/` — seis páginas históricas de detalhe; Buenos Aires, Montevidéu, Cidade do México, Santiago, Salvador e Foz do Iguaçu também possuem URLs próprias.
- `/roteiros/` — oito cenários com duração e viajantes pré-configurados..
- `/comparar/` — seleção e comparação.
- `/planejar/` — simulador; aceita `?destino=<slug>`.
- `/sobre/` — explicação do projeto e limpeza local do estado.

O build gera cada rota como um diretório com seu próprio `index.html`, sem redirecionar tudo para uma página única. A hospedagem precisa servir arquivos estáticos, com suporte normal a index.html em diretórios. Use `dist/` como saída; a home versionada em `index.html` espelha a página inicial gerada pelo script.

## Arquitetura

- `scripts/build.py`: dados editoriais e templates de páginas, com lista explícita de arquivos estáticos permitidos.
- `css/portfolio.css`: layout responsivo.
- `app.js`: filtros, seleção, simulação, carrossel, exportação e persistência de sessão.
- `scripts/travel_data.py`: roteiros com fontes de turismo e valores hipotéticos para demonstração, não tarifários. O build produz travel-data.js.
- `css/img/`: seis fotos locais já publicadas na versão anterior e seis fotografias documentais licenciadas, convertidas em WebP; veja autores, links e licenças na seção Créditos de imagens da página Sobre e em scripts/travel_data.py.
- `tests/smoke.py`: cenários de navegação e validação no Chromium.

Os arquivos legados originais são preservados no Git, mas não são copiados para `dist/`.

## Testar

Com o servidor local em execução:

```bash
python3 -m pip install playwright
python3 -m playwright install chromium
python3 tests/smoke.py
```

Opcionalmente, `CHROMIUM_PATH=/caminho/chromium` usa um Chromium instalado e `BASE_URL=http://localhost:8000` seleciona outro endereço. Os testes executam todo o fluxo: links diretos e volta/avanço, catálogo, comparação, simulação, validação, sessão, limpeza, imagens, largura mobile e ausência de chamadas externas.

## Licença

Veja [LICENSE](LICENSE). As seis imagens originais mantêm os nomes de procedência Pexels e suas respectivas condições de uso; não pertencem à licença do código. As seis fotografias adicionadas mantêm respectivamente as licenças de domínio público, CC BY 2.0, CC0 1.0, CC0 1.0, CC BY 2.0 e CC BY-SA 4.0 indicadas na página Sobre.
