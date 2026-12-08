"""Reduce terrestrial and airborne observations to residual disturbances."""

from modules.Remove_module.Aereal_processing.Main_Procesamiento_aereos import (
    procesamiento_aereos as remove_airborne,
)
from modules.Remove_module.Terrestrial_processing.Main_Procesamiento_terrestres import (
    procesamiento_terrestres as remove_terrestrial,
)

__all__ = ["remove_airborne", "remove_terrestrial"]
