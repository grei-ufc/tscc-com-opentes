# Como Exportar e Editar os Gráficos (SVG)

Os dashboards são gerados em **SVG** com texto editável, prontos para artigos e apresentações.

## Problema

Você precisa de figuras individuais, em alta qualidade, e eventualmente ajustar rótulos manualmente.

## Solução

### 1. Localizar os arquivos

Após a simulação, em `mosaik-dir/`:

* **Dashboards completos:** `grafico_trafego_Geral.svg`, `grafico_trafego_<Tecnologia>.svg`, `grafico_trafego_Anel.svg` / `…_Arvore.svg`.
* **Painéis isolados:** `grafico_trafego_Geral_<painel>_<Topologia>.svg` (ex.: `…_latencia_Anel.svg`, `…_pdr_Anel.svg`). O título de cada um leva o nome da topologia, então a figura faz sentido sozinha.

### 2. Editar o texto

Em cada `plot_results_*.py`:

```python
matplotlib.rcParams['svg.fonttype'] = 'none'
```

`'none'` mantém o texto como **texto** (editável no Inkscape, Illustrator, Canva), mas depende de a fonte existir na máquina. Para aparência idêntica em qualquer máquina (sem edição de texto), troque para `'path'`.

### 3. Converter para PDF/PNG

```bash
inkscape grafico_trafego_Geral.svg --export-type=pdf
inkscape grafico_trafego_Geral.svg --export-type=png --export-dpi=300
# ou: rsvg-convert -f pdf -o saida.pdf grafico_trafego_Geral.svg
```

### 4. Regenerar sem rodar a co-simulação

Se `results.csv` e os JSONs de `omnet-dir/` já existem, rode só o plotador, **dentro de `mosaik-dir/`**:

```bash
cd mosaik-dir
OMNET_DIR=../omnet-dir python plot_results_anel.py     # ou _star, _arvore, _hibrida
```

Os scripts procuram os JSONs em `$OMNET_DIR`, `/omnet-dir/`, `../omnet-dir/` e no diretório atual (nessa ordem). Eles esperam `results.csv` **no diretório corrente**.

!!! note "Chamada de função"
    Os scripts expõem `gerar_graficos()` (e o `scenario.py` aceita também nomes alternativos como `gerar_grafico_anel`). Para chamar manualmente:
    ```bash
    python -c "import plot_results_anel as p; p.gerar_graficos()"
    ```

### 5. Mudar o tema de cores

As cores por tecnologia estão em dicionários no topo dos scripts (`_COR_TECH` na árvore/híbrida; `cores_tech` no anel/estrela). Mantê-las iguais entre topologias facilita comparar figuras.

---

## Guias Relacionados

* 🎓 **Tutorial:** [Lendo os dashboards](../tutorials/lendo-os-dashboards.md)
* 📖 **Referência:** [API dos dashboards](../reference/api-dashboards.md) · [Artefatos gerados](../reference/artefatos-gerados.md)
