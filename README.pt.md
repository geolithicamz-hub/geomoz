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

| Dataset | Registos | Função | Fonte Primária |
|---------|----------|--------|----------------|
| **Províncias** | 11 | `read_province()` | INE Moçambique (2017) |
| **Distritos** | 161 | `read_district()` | INE Moçambique (2017) |
| **Postos Administrativos** | 459 | `read_admin_post()` | INE Moçambique (2017) |
| **Aldeias / Povoações** | ~11.524 | `read_village()` | INE Moçambique (2017) |
| **Geologia Nacional** | ~50.000 | `read_geology()` | [MIREME / DNGM (MIS)](https://mis.mireme.gov.mz/) (2006) |

---

## Documentação

- **[API Reference (English)](docs/api-reference-en.md)** — Referência técnica em inglês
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
