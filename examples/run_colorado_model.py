"""Run both Colorado cases from prepared inputs using the public API."""

import argparse
from pathlib import Path

from qgeoidgravsrbf import modelar_cuasigeoide

from compare_colorado_install import colorado_input_configuration


def use_bundled_observations(config):
    """Replace prepared residuals with the Colorado Remove configuration."""
    from qgeoidgravsrbf import Data

    models = config["models"]
    topo = models["topography"]
    ground_topo = topo.with_name("dV_ELL_Earth2014_plusGRS80.gfc")
    ground, flight = Data.Colorado.observation_options()
    ground.update(
        path_gfc_model1=models["ggm"], path_gfc_model2=ground_topo,
        path_gfc_model3=ground_topo,
        Ruta_ERTM2160=models["ertm_height"].with_name("Perturbaciones_Gravedad_ERTM_2160.tif"),
    )
    flight.update(path_gfc_model1=models["ggm"], path_gfc_model2=topo, path_gfc_model3=topo)
    config.update(terrestrial=ground, airborne=flight)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prepared_root", type=Path, help="Colorado checkout with local inputs")
    parser.add_argument("workspace", type=Path, help="Directory for new run results")
    parser.add_argument("--degree", type=int, default=720, help="Inclusive SRBF maximum degree")
    parser.add_argument("--bundled", action="store_true",
                        help="Run Remove from packaged Colorado gravity instead of local residuals")
    args = parser.parse_args()
    config = colorado_input_configuration(args.prepared_root, args.workspace, args.degree)
    if args.bundled:
        use_bundled_observations(config)
    config["compute"]["diagnostics"] = False
    result = modelar_cuasigeoide(**config)
    for case in config["compute"]["cases"]:
        path = result / "6_Resultados" / f"f{args.degree}" / case
        print(path / f"Qgeoide_Gravimetrico_f{args.degree}.tif")


if __name__ == "__main__":
    main()
