# GeoMoz — Dados Geográficos de Moçambique

*Ler em: [English](README.md) | **Português***

<p align="center">
  <a href="https://github.com/geolithicamz-hub/geomoz/actions/workflows/ci.yml"><img src="https://github.com/geolithicamz-hub/geomoz/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://pypi.org/project/geomoz/"><img src="https://img.shields.io/pypi/v/geomoz.svg" alt="PyPI"></a>
  <a href="https://pypi.org/project/geomoz/"><img src="https://img.shields.io/pypi/pyversions/geomoz.svg" alt="Python"></a>
  <img src="https://img.shields.io/badge/R-GeoMozR-blue.svg" alt="R">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License">
</p>

**GeoMoz** é uma biblioteca Python open-source que fornece acesso padronizado e reproduzível a dados geográficos de Moçambique, incluindo divisões administrativas (11 províncias, 161 distritos, 459 postos administrativos e ~11.524 aldeias — INE) e cartografia geológica nacional (MIREME / DNGM), além de ferramentas espaciais preparadas para o cruzamento das zonas UTM 36S/37S e utilitários de citação científica.

Inspirado no [`geobr`](https://github.com/ipeaGIT/geobr) (Brasil).

> **Pacote complementar em R:** Veja a pasta [`R/`](R/) para o **GeoMozR**.

---

## Instalação

```bash
pip install geomoz
```

Com dependências de visualização (`matplotlib`, `folium`, `contextily`, `seaborn`):

```bash
pip install "geomoz[viz]"
```

---

## Uso Rápido

```python
import geomoz

# Carregar províncias e calcular áreas geodésicas rigorosas (WGS 84)
provincias = geomoz.read_province()
provincias = geomoz.calculate_area(provincias, unit="km2", method="geodesic")
print(provincias[["Provincia", "area_km2"]])

# Recortar a geologia nacional (MIREME / DNGM) para uma província
geo_tete = geomoz.geology_by_province(name_province="Tete")
print(f"Polígonos geológicos em Tete: {len(geo_tete)}")

# Obter citação científica formatada dos dados (APA ou BibTeX)
print(geomoz.cite("geology", "apa"))
print(geomoz.get_provenance())
```

---

## Dados Disponíveis

Use `geomoz.read("<camada>")` ou os atalhos `read_*()` para carregar qualquer uma das **11 camadas oficiais** em 4 domínios (`geomoz.list_datasets()`):

| Domínio | Camada (`geomoz.read(...)`) | Registos | Ano | Fonte Primária |
| :--- | :--- | :---: | :---: | :--- |
| `admin` | `province`, `district`, `admin_post`, `village` | 11 / 161 / 459 / ~11.524 | 2017 | INE Moçambique |
| `geoscience` | `geology` | ~50.000 | 2006 | [MIREME / DNGM (MIS)](https://mis.mireme.gov.mz/) |
| `geoscience` | `soils` | 2.526 | 1995 | [INIA / IIAM (Data Portal MZ)](https://dataportal.co.mz/dataset/116) |
| `geoscience` | `basins` | 58 | 2015 | [DNGRH (Data Portal MZ)](https://dataportal.co.mz/dataset/118) |
| `geoscience` | `rivers` | 6.343 | 2015 | [DNGRH (Data Portal MZ)](https://dataportal.co.mz/dataset/120) |
| `environment` | `protected_areas` | 33 | 2021 | [BIOFUND (Data Portal MZ)](https://dataportal.co.mz/dataset/8) |
| `infrastructure` | `health` | 1.573 | 2020 | [MISAU (Data Portal MZ)](https://dataportal.co.mz/dataset/12) |
| `infrastructure` | `schools` | 9.535 | 2022 | [MEC / MINEDH (Data Portal MZ)](https://dataportal.co.mz/dataset/32) |

---

## Documentação

- **[Tutoriais Científicos (English)](docs/tutorials-en.md)** — Exemplos completos (UTM 36S/37S, multi-domínio, WDPA, citações)
- **[API Reference (English)](docs/api-reference-en.md)** — Referência técnica em inglês
- **[Proveniência e Licenciamento de Dados](docs/data-provenance.md)** — Fontes oficiais, política WDPA e registo de limpeza ETL
- **[Guia Completo](docs/guia-completo.md)** — Documentação detalhada em português
- **[Tutorial Educativo](docs/tutorial.md)** — Guia passo a passo
- **[Referência Rápida](docs/referencia-rapida.md)** — Consulta rápida
- **[Mapeamento Geológico](docs/mapeamento-geologico.md)** — Exemplos de mapas geológicos
- **[Exemplos](examples/)** — Scripts de exemplo
- **[Como Contribuir](CONTRIBUTING.md)** — Guia de contribuição e testes
- **[Changelog](CHANGELOG.md)** — Histórico de versões

---

## Licença

MIT License — consulte [LICENSE](LICENSE).
