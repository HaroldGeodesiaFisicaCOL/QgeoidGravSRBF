"""Callable SRBF analysis and restoration stages."""

from importlib import import_module

_ROUTINES = "modules.Compute_module.4_Rutinas_encerradas"
_EXPORTS = {
    "build_design_matrix": ("Calc_puntual_optimizado_partes", "calcular_matriz_diseno_gpu"),
    "estimate_variance_components": ("VCE06042026C", "iterative_estimation"),
    "generate_reuter_grid": ("ReuterGrid", "generador_Reuter_grid"),
    "restore_height_anomaly": ("Restore1", "restore_iterativo"),
}

__all__ = list(_EXPORTS)


def __getattr__(name):
    if name not in _EXPORTS:
        raise AttributeError(name)
    module, function = _EXPORTS[name]
    return getattr(import_module(f"{_ROUTINES}.{module}"), function)
