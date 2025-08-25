from typing import Any, Dict, List, Tuple
from joblib import Parallel, delayed
import os

def run_parallel(func, items: List[Tuple], n_jobs: int = 2) -> List[Any]:
    return Parallel(n_jobs=n_jobs)(delayed(func)(*args) for args in items)
