"""Execute the canonical notebook in order from a local input."""
import argparse
import json
import os
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True, help="SensEURCity v3.0.0 ZIP or extracted source directory.")
    parser.add_argument("--output", type=Path, default=Path("runs"), help="Directory for the new results ZIP and staging files.")
    args = parser.parse_args()
    archive = args.archive.expanduser().resolve()
    if not archive.exists():
        parser.error(f"Input does not exist: {archive}")
    output = args.output.expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)
    os.environ["CO_INPUT_ZIP"] = str(archive)
    os.environ["CO_OUTPUT_ROOT"] = str(output)
    os.environ["MPLBACKEND"] = "Agg"

    notebook = Path(__file__).resolve().parents[1] / "notebooks/co_sensor_reporting.ipynb"
    cells = json.loads(notebook.read_text(encoding="utf-8"))["cells"]
    scope = {"__name__": "__main__"}
    for index, cell in enumerate(cells):
        if cell["cell_type"] == "code":
            print(f"Executing notebook cell {index}", flush=True)
            exec(compile("".join(cell["source"]), f"{notebook.name}:cell-{index}", "exec"), scope)


if __name__ == "__main__":
    main()
