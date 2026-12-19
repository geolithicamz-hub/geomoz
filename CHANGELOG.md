# Changelog

Todas as mudanças relevantes deste projeto são documentadas neste ficheiro.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/),
e o projeto adere ao [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [0.2.0] - 2026-12-19

### Adicionado
- Leitor universal conciso `geomoz.read(dataset, province=..., **filters)` e
  catálogo por domínios `geomoz.list_datasets(domain=...)` (`admin`,
  `geoscience`, `environment`, `infrastructure`), integrando 6 novas camadas
  oficiais curadas: `soils` (INIA/IIAM 1995), `basins` e `rivers` (DNGRH 2015),
  `protected_areas` (BIOFUND 2021), `health` (MISAU 2020) e `schools` (MEC 2022).
- Leitor local compatível com licenças restritivas `geomoz.load_wdpa(path, province=..., iucn_cat=..., desig_eng=...)`
  para bases oficiais WDPA / Protected Planet (UNEP-WCMC & IUCN), com citação automática via `geomoz.cite("wdpa")`.
- Documentação expandida em inglês: `docs/tutorials-en.md` e `docs/data-provenance.md`.
- Revisão fixa do dataset no Hugging Face (`DEFAULT_DATA_REVISION`) e verificação
  criptográfica automática **SHA-256** (`verify_checksum`) para reprodutibilidade
  exata bit-a-bit; resolução *offline-first* (`local_files_only=True`) para uso em campo.
- Proveniência explícita de CRS original vs. harmonizado (`source_crs="EPSG:4130"`
  para a geologia MIREME/DNGM → `EPSG:4326`) em `get_provenance()` e `docs/data-provenance.md`.
- Removido ORCID fictício `0000-0000-0000-0000` em `R/DESCRIPTION`.
- Pipeline reproduzível de limpeza topológica, normalização e empacotamento
  GeoPackage em `scripts/prepare_datasets.py`.
- Cálculo de área rigoroso em `calculate_area(gdf, unit="km2", method="geodesic" | "utm")`:
  suporta área geodésica elipsoidal WGS 84 (`pyproj.Geod`, padrão) e área UTM com
  divisão real ao longo do meridiano 36°E (Zonas UTM 36S `EPSG:32736` e 37S `EPSG:32737`).
- Módulo de proveniência e citação científica (`geomoz.citation`):
  `get_provenance()` e `cite(target="geomoz", fmt="apa" | "bibtex")`,
  com fontes institucionais explícitas (INE Moçambique e MIREME / DNGM `https://mis.mireme.gov.mz/`).
- Aliases concisos para a API pública: `list_geographies()`, `list_years()`,
  `get_hierarchy()`, `plot_districts()`, `plot_hierarchy()`, `plot_villages()`,
  `plot_geology()` e `compare_maps()` (mantendo total compatibilidade com os nomes anteriores).
- Suporte opcional à simplificação topológica (`simplify_tolerance`) nas funções
  `read_province`, `read_district`, `read_admin_post` e `read_geology`.
- Variável de ambiente `GEOMOZ_CACHE_DIR` para controlar o diretório unificado de cache.
- Suíte abrangente de testes unitários offline (`tests/test_unit_offline.py`) com
  fixtures sintéticos GeoPackage cobrindo leitores, operações espaciais, cruzamento
  UTM 36°E, cache, citações e utilitários de visualização.
- Ficheiros de governança e documentação bilíngue: `README.md` em inglês,
  `README.pt.md` em português, `docs/api-reference-en.md`, `CONTRIBUTING.md`,
  `CODE_OF_CONDUCT.md`, `CITATION.cff` e templates de Issues no GitHub.

### Corrigido
- `_handle_cross_zone_area` e `_split_by_utm_meridian` em `geomoz/spatial.py`
  agora dividem realmente geometrias ao longo do meridiano 36°E em vez de ignorar
  a linha de corte.
- `link_district_province`, `link_admin_post_district` e `link_village_district`
  deixam de duplicar colunas `geometry_x`/`geometry_y` nos merges por atributo,
  preservando a coluna de geometria ativa do `GeoDataFrame`.
- `get_hierarchical_data(..., spatial=True)` trata colisões de sufixo de colunas
  (`Provincia_left`/`Provincia_right`) sem lançar `KeyError`.
- Validação explícita do parâmetro `year` e suporte a códigos numéricos inteiros
  (ex.: `code_province=1`, `code_geology=3`) nas funções `read_*`.
- Cache unificado em `~/.cache/geomoz/query_cache` utilizando GeoPackage (`.gpkg`)
  em vez de `pickle`.
- Removidas entradas duplicadas em `geomoz.__all__`, código morto em
  `geology_by_province` e link quebrado para `ARTIGO_GEOMOZ.md` no README.

## [0.1.4] - 2026-06-28

### Corrigido
- `geology_by_district` e `geology_by_admin_post` passavam código **e**
  nome ao mesmo tempo para as funções de leitura, gerando
  `ValueError: Cannot specify both ...`. Agora passam apenas o filtro
  fornecido.
- `read_village` referenciava colunas inexistentes (`CodPov`/`Povoacao`),
  quebrando qualquer filtro. As colunas passam a ser **normalizadas** para
  `Povoacao`, `Posto`, `Distrito`, `Provincia`, `Latitude`, `Longitude`,
  consistentes com as outras camadas (ex.: `villages[villages["Provincia"]
  == "Nampula"]` agora funciona).
- `plot_provinces` usava `matplotlib.cm.get_cmap`, removido no matplotlib
  3.9+. Substituído por `plt.get_cmap`.

### Alterado
- As legendas dos utilitários de plot (`quick_map`,
  `plot_villages_with_names`) passam a ficar **fora** da área do mapa, para
  não sobrepor a figura.
- Guias de uso revistos: exemplos de mapa por era geológica agora
  normalizam a coluna `ERA` (que mistura maiúsculas/subdivisões) e
  desenham sempre um mapa; nomes de distrito corrigidos
  (ex.: `"Cidade de Tete"`); legendas colocadas fora do mapa.

### Adicionado
- Testes de integração (marcados como `network`) cobrindo os fluxos reais
  dos guias: filtragem por província, `geology_by_*`, classificação de
  eras e renderização dos utilitários de plot.

## [0.1.3] - 2026-06-28

### Corrigido
- Metadados de empacotamento no PyPI: o pacote publicado passa a declarar
  corretamente **Python >= 3.9** (a 0.1.2 no PyPI ainda anunciava >= 3.8,
  incompatível com `geopandas >= 0.14`).

### Alterado
- Mensagens de runtime (`print`/erros) sem emojis, para uma apresentação
  mais limpa.
- README com badges dinâmicos de CI e PyPI; documentação consolidada em
  `docs/`.

## [0.1.2] - 2026-06-28

### Corrigido
- `import geomoz` deixava de funcionar quando o matplotlib não estava
  instalado. As funções de plotagem passam a ser importadas de forma
  preguiçosa (PEP 562), com mensagem de erro acionável a apontar para
  `pip install 'geomoz[viz]'`.
- `list_geomoz`, `list_available_geographies` e `get_dataset_info`
  lançavam `KeyError` por falta de colunas (`function`, `geography`,
  `source`) nos metadados. Os metadados foram completados.
- Removida a flag `resume_download`, deprecada no `huggingface_hub`.

### Alterado
- Requisito mínimo passa para **Python >= 3.9**, alinhado à dependência
  `geopandas >= 0.14`.
- Versão mantida numa única fonte de verdade (`geomoz/__init__.py`).
- `numpy` declarado no extra opcional `viz`.
- Distribuição de código-fonte (sdist) reduzida de ~16 MB para ~22 KB,
  restringindo o conteúdo ao pacote e metadados essenciais.
- Documentação reorganizada na pasta `docs/`; emojis removidos de toda a
  documentação e das mensagens de runtime.

### Removido
- Módulos mortos `core.py` e `utils.py` (sombreado), os exports legados
  quebrados (`list_geometries`, `list_provinces`) e ficheiros `*_old.py`.

### Adicionado
- Integração contínua (GitHub Actions) testando Python 3.9, 3.10 e 3.12,
  com verificação de que o pacote importa sem os extras de visualização.
- Suíte de testes reescrita, separando testes offline de testes de rede
  (`pytest -m "not network"`).
- Artigo técnico `ARTIGO_GEOMOZ.md`.

## [0.1.1] - 2025

### Adicionado
- Primeira versão publicada no PyPI: leitura de províncias, distritos,
  postos administrativos, localidades e geologia de Moçambique, com
  download automático a partir do Hugging Face.

[0.2.0]: https://github.com/geolithicamz-hub/geomoz/releases/tag/v0.2.0
[0.1.4]: https://github.com/geolithicamz-hub/geomoz/releases/tag/v0.1.4
[0.1.3]: https://github.com/geolithicamz-hub/geomoz/releases/tag/v0.1.3
[0.1.2]: https://github.com/geolithicamz-hub/geomoz/releases/tag/v0.1.2
[0.1.1]: https://github.com/geolithicamz-hub/geomoz/releases/tag/v0.1.1
