"""Dynamic OSS Tool Asset Dispatcher & SVG Generator for manim-engine."""
import os
import sys
import tempfile
import traceback

from engine.console import logger


def generate_asset(el: dict, asset_dir: str) -> str | None:
    """Generate image/vector file on-the-fly using external OSS tools (schemdraw, matplotlib, graphviz, tikz, rdkit)."""
    tool = el.get("tool", "").lower()
    asset_id = el.get("id", "asset")
    out_base = os.path.join(asset_dir, f"{asset_id}")
    out_svg = f"{out_base}.svg"
    out_png = f"{out_base}.png"
    os.makedirs(asset_dir, exist_ok=True)

    if el.get("force_rebuild", False):
        if os.path.isfile(out_png): os.remove(out_png)
        if os.path.isfile(out_svg): os.remove(out_svg)

    try:
        if tool == "schemdraw":
            if os.path.isfile(out_svg): os.remove(out_svg)
            if os.path.isfile(out_png) and not el.get("force_rebuild", False):
                return out_png
            return _generate_schemdraw(el, out_svg, out_png)

        if os.path.isfile(out_svg) and not el.get("force_rebuild", False):
            return out_svg

        if tool in ("matplotlib", "plot"):
            return _generate_matplotlib(el, out_svg)
        elif tool in ("graphviz", "dot"):
            return _generate_graphviz(el, out_svg)
        elif tool == "tikz":
            return _generate_tikz(el, out_svg)
        elif tool in ("rdkit", "molecule"):
            return _generate_rdkit(el, out_svg)
    except Exception as e:
        logger.error(f"Failed to generate OSS asset '{asset_id}' using tool '{tool}': {e}")
        return None

    return None


def _generate_schemdraw(el: dict, out_svg: str, out_png: str) -> str:
    """Generate dark-themed circuit diagram PNG using schemdraw."""
    import schemdraw
    import schemdraw.elements as elm

    schemdraw.theme("dark")
    code = el.get("code")
    components = el.get("components", [])

    d = schemdraw.Drawing(show=False)
    if code:
        loc = {"d": d, "elm": elm, "schemdraw": schemdraw, "out_svg": out_svg, "out_png": out_png}
        exec(code, loc)
        if os.path.isfile(out_png):
            return out_png
        if os.path.isfile(out_svg):
            return out_svg

    elif components:
        for comp in components:
            ctype = comp.get("type", "Resistor")
            elem_cls = getattr(elm, ctype, elm.Resistor)
            kwargs = {}
            if "label" in comp:
                kwargs["label"] = comp["label"]
            d.add(elem_cls(**kwargs))

    fig = d.draw(show=False)
    fig.save(out_png)
    return out_png


def _generate_matplotlib(el: dict, out_svg: str) -> str:
    """Generate math/data plot SVG using matplotlib."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(6, 4))
    fig.patch.set_facecolor("none")
    ax.set_facecolor("none")

    code = el.get("code")
    expr = el.get("expr") or el.get("equation")

    if code:
        loc = {"plt": plt, "fig": fig, "ax": ax, "np": __import__("numpy")}
        exec(code, loc)
    elif expr:
        import numpy as np
        x = np.linspace(el.get("xmin", -5), el.get("xmax", 5), 200)
        loc = {"x": x, "np": np}
        y = eval(expr, loc)
        ax.plot(x, y, color=el.get("color", "yellow"), linewidth=2)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("white")
    ax.spines["bottom"].set_color("white")
    ax.xaxis.label.set_color("white")
    ax.yaxis.label.set_color("white")
    ax.tick_params(colors="white")

    plt.tight_layout()
    plt.savefig(out_svg, format="svg", transparent=True)
    plt.close(fig)
    return out_svg


def _generate_graphviz(el: dict, out_svg: str) -> str:
    """Generate graph/network diagram SVG using graphviz."""
    import graphviz

    dot_str = el.get("dot", "digraph { A -> B; }")
    src = graphviz.Source(dot_str)
    raw_svg = src.pipe(format="svg")
    with open(out_svg, "wb") as f:
        f.write(raw_svg)
    return out_svg


def _generate_tikz(el: dict, out_svg: str) -> str:
    """Generate LaTeX TikZ figure SVG."""
    code = el.get("code", "\\draw (0,0) -- (1,1);")
    doc = (
        "\\documentclass[tikz,border=2pt]{standalone}\n"
        "\\begin{document}\n"
        "\\begin{tikzpicture}\n"
        f"{code}\n"
        "\\end{tikzpicture}\n"
        "\\end{document}\n"
    )
    with tempfile.TemporaryDirectory() as tmpdir:
        tex_file = os.path.join(tmpdir, "fig.tex")
        with open(tex_file, "w", encoding="utf-8") as f:
            f.write(doc)
        import subprocess
        subprocess.run(["pdflatex", "-interaction=batchmode", "fig.tex"], cwd=tmpdir, capture_output=True)
        pdf_file = os.path.join(tmpdir, "fig.pdf")
        if os.path.isfile(pdf_file):
            subprocess.run(["pdftocairo", "-svg", pdf_file, out_svg], capture_output=True)
            if os.path.isfile(out_svg):
                return out_svg
    raise RuntimeError("LaTeX TikZ compilation to SVG failed")


def _generate_rdkit(el: dict, out_svg: str) -> str:
    """Generate 2D chemical structure SVG using RDKit."""
    from rdkit import Chem
    from rdkit.Chem import Draw

    smiles = el.get("smiles", "CC(=O)O")
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"Invalid SMILES string: {smiles}")

    drawer = Draw.rdMolDraw2D.MolDraw2DSVG(400, 400)
    drawer.DrawMolecule(mol)
    drawer.FinishDrawing()
    svg_txt = drawer.GetDrawingText()

    with open(out_svg, "w", encoding="utf-8") as f:
        f.write(svg_txt)
    return out_svg


def preprocess_plan_assets(plan: dict, plan_dir: str) -> dict:
    """Preprocess plan elements: trigger OSS generators for elements specifying 'tool'."""
    asset_dir = os.path.join(plan_dir, ".engine", "assets")

    for seg in plan.get("segments", []):
        if seg.get("kind") == "diagram":
            for el in seg.get("elements", []):
                if "tool" in el:
                    asset_path = generate_asset(el, asset_dir)
                    if asset_path and os.path.isfile(asset_path):
                        if asset_path.endswith(".png"):
                            el["type"] = "image"
                        else:
                            el["type"] = "svg"
                        el["file"] = asset_path

    return plan
