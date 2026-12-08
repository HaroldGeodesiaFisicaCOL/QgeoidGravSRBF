"""Launch external MATLAB batch jobs."""

import subprocess
from pathlib import Path


def run_matlab_batch(matlab_exe, mfile_dir, mfile_name, *, timeout=None):
    script = Path(mfile_name).stem
    directory = Path(mfile_dir).resolve().as_posix().replace("'", "''")
    command = [str(matlab_exe), "-batch", f"cd('{directory}'); {script}"]
    print(f"MATLAB batch script: {script}", flush=True)
    subprocess.run(command, check=True, timeout=timeout)
