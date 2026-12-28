import ast
import sys
from importlib.metadata import version
from pathlib import Path

print("file\timport\tdistribution\tversion\tnames")
for path in sorted(Path(__file__).resolve().parent.glob("*.py")):
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            imports = [(n.name, "module") for n in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports = [(node.module, ",".join(n.name for n in node.names))]
        else:
            continue
        for package, names in imports:
            key = package.split(".")[0]
            if key in sys.stdlib_module_names:
                dist, v = "CPython", sys.version.split()[0]
            elif key in {"parallel", "sky", "detector", "tess", "blind_s19_ccd4_astrometry"}:
                dist, v = "repository", "source"
            else:
                dist = key.replace("_", "-")
                v = version(dist)
            print(path.name, package, dist, v, names, sep="\t")
