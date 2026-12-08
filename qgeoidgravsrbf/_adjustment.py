"""Load a common design and observation ordering for VCE and the L-curve."""

import numpy as np
import pandas as pd


def load_adjustment_groups(manifest):
    inputs = pd.read_csv(manifest, sep="\t", header=None)
    matrices, vectors, projects = [], [], []
    for row in inputs.itertuples(index=False, name=None):
        matrix_path, observation_path = row[:2]
        grouped = len(row) >= 3 and str(row[2]).strip().lower() in {"si", "sí"}
        matrix = np.load(matrix_path)
        observations = pd.read_csv(observation_path, sep="\t")
        vector = observations["Perturbaciones_residuales"].to_numpy().reshape(-1, 1) / 1e5
        if matrix.ndim != 2 or matrix.shape[0] != len(vector):
            raise ValueError(f"Matrix rows must match the observations in {observation_path}")
        if grouped:
            labels = observations["Proyecto"]
            if labels.isna().any():
                raise ValueError(f"Each grouped observation requires a Proyecto in {observation_path}")
            for project in labels.unique():
                selected = (labels == project).to_numpy()
                matrices.append(matrix[selected, :])
                vectors.append(vector[selected])
                projects.append(project)
        else:
            matrices.append(matrix)
            vectors.append(vector)
            projects.append("Terrestres")
    return matrices, vectors, projects
