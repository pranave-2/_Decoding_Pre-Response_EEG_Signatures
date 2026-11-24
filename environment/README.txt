Use environment/requirements.txt or environment/environment.yml (the exact package versions of the analyses). environment/pip_freeze.txt (release R1) is a full dump of the authors machine and contains machine-specific paths; it is kept for completeness only.
Run with one BLAS thread per worker: OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1. Hardware: Apple laptop, 8 cores, 8 GB RAM.
