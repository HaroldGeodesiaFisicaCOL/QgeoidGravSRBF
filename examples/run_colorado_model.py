"""Run both Colorado cases from prepared inputs using the public API."""

import argparse
from pathlib import Path

from qgeoidgravsrbf import modelar_cuasigeoide

from compare_colorado_install import colorado_input_configuration


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prepared_root", type=Path, help="Colorado checkout with local inputs")
    parser.add_argument("workspace", type=Path, help="Directory for new run results")
    parser.add_argument("--degree", type=int, default=720, help="Inclusive SRBF maximum degree")
    args = parser.parse_args()
    config = colorado_input_configuration(args.prepared_root, args.workspace, args.degree)
    config["compute"]["diagnostics"] = False
    result = modelar_cuasigeoide(**config)
    for case in config["compute"]["cases"]:
        path = result / "6_Resultados" / f"f{args.degree}" / case
        print(path / f"Qgeoide_Gravimetrico_f{args.degree}.tif")


if __name__ == "__main__":
    main()
