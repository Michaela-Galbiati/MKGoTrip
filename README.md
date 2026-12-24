# MK GO! TRIP

Protótipo front-end de uma experiência de viagens, criado por Michaela Galbiati. Apresenta os seis destinos nacionais e internacionais do projeto original em uma vitrine responsiva.

## Funcionalidades

- Busca por destino, sem distinção de maiúsculas ou acentos.
- Filtros combináveis por categoria e feedback de resultados.
- Seleção de destino em um formulário demonstrativo local, sem coleta ou envio de dados.
- Navegação por teclado, foco visível, design responsivo e suporte a movimento reduzido.

Não é uma agência ativa nem um sistema de reservas: não há preços atuais, API, backend, pagamento ou inscrição real.

## Executar

Requer Python 3. Não é necessário instalar dependências JavaScript.

```bash
python3 scripts/build.py
python3 -m http.server 8000 --directory dist
```

Abra http://localhost:8000.

## Arquitetura

- `index.html`: conteúdo semântico do catálogo.
- `css/portfolio.css`: layout responsivo e identidade visual.
- `app.js`: filtro e simulação de interesse utilizando APIs do DOM.
- `css/img/`: imagens originais.
- `scripts/build.py`: exportação estática mínima em `dist/`; exclui arquivos legados e imagens não utilizadas.
- `tests/smoke.py`: teste da experiência no Chromium.

Os arquivos antigos de Bootstrap, jQuery e Sass permanecem no repositório por preservação do trabalho original, mas não são necessários para executar esta versão.

## Testar

Com o servidor local em execução:

```bash
python3 -m pip install playwright
python3 -m playwright install chromium
python3 tests/smoke.py
```

Opcionalmente use `CHROMIUM_PATH=/caminho/chromium` para um Chromium instalado e `BASE_URL=http://localhost:8000` para uma URL alternativa.

## Licença

Veja [LICENSE](LICENSE). As imagens originais possuem nomes que indicam procedência Pexels; permanecem sujeitas às respectivas condições de uso.
