"""Remove upstream browser launchers while retaining guarded navigation for DRA."""
import ast
from pathlib import Path
import sysconfig


METHODS = {
    "PlaywrightHTMLDownloader": {
        "_fetch_html", "_fetch_with_crawl4ai", "_fetch_with_playwright",
        "_crawl4ai_route_guard", "_crawl4ai_ws_guard", "_reapply_hop_cookies",
    },
    "AutoHTMLDownloader": {
        "_get_playwright_downloader", "_has_spa_signals", "_fetch_html",
        "download", "download_with_result", "close",
    },
}


def rewrite(path):
    source = path.read_text(encoding="utf-8")
    module = ast.parse(source, filename=str(path))
    lines = source.splitlines(keepends=True)
    edits = []
    classes = {node.name: node for node in module.body if isinstance(node, ast.ClassDef)}
    for name, remove in METHODS.items():
        cls = classes[name]
        methods = {node.name: node for node in cls.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
        for method in remove & methods.keys():
            node = methods[method]
            start = min(item.lineno for item in [node, *node.decorator_list])
            edits.append((start - 1, node.end_lineno, ""))
        docstring = cls.body[0]
        label = ("Shared guarded navigation for the DRA article renderer." if name == "PlaywrightHTMLDownloader"
                 else "Static HTML downloader with a compatible constructor.")
        if isinstance(docstring, ast.Expr) and isinstance(docstring.value, ast.Constant) and isinstance(docstring.value.value, str):
            edits.append((docstring.lineno - 1, docstring.end_lineno, f'    """{label}"""\n'))
    for start, end, replacement in sorted(edits, reverse=True):
        lines[start:end] = [replacement] if replacement else []
    result = "".join(lines)
    tree = ast.parse(result, filename=str(path))
    if any(isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and
           node.name in {"_fetch_with_crawl4ai", "_fetch_with_playwright"} for node in ast.walk(tree)):
        raise ValueError(f"Legacy launchers remain in {path}")
    path.write_text(result, encoding="utf-8")


if __name__ == "__main__":
    package = Path(sysconfig.get_path("purelib")) / "local_deep_research"
    rewrite(package / "research_library/downloaders/playwright_html.py")
