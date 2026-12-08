"""Acquire and prepare the background models used by the workflow."""

from modules.Download_spherical_harmonics.Download_spherical_harmonics import (
    descargar_modelo_icgem as download_icgem,
)
from modules.Download_spherical_harmonics.Dowloand_grid_Model import (
    generate_download_ERTM2160 as download_ertm_tiles,
)
from modules.Download_spherical_harmonics.Dowloand_SRTM import (
    generar_modelo_srtm as build_srtm_grid,
)
from modules.Download_spherical_harmonics.EGM_96.Expansion_EGM96 import (
    expansion_EGM96 as expand_egm96,
)
from modules.Download_spherical_harmonics.ERTM2160 import (
    generar_modelo_ertm2160 as build_ertm_grid,
)

__all__ = [
    "build_ertm_grid", "build_srtm_grid", "download_ertm_tiles",
    "download_icgem", "expand_egm96",
]
