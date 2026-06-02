import numpy as np
import random
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['TF_DETERMINISTIC_OPS'] = '1'
os.environ['PYTHONHASHSEED'] = str(42)
# Uncomment the following line for fully deterministic LSTM results on any hardware:
os.environ['CUDA_VISIBLE_DEVICES'] = '-1'

RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)
random.seed(RANDOM_SEED)

try:
    import tensorflow as tf
    tf.random.set_seed(RANDOM_SEED)
    tf.config.threading.set_inter_op_parallelism_threads(1)
    tf.config.threading.set_intra_op_parallelism_threads(1)
except ImportError:
    tf = None

from src.simulator import run_all, get_data_path, export_results_csv
from src.evaluation import generate_all_figures

if __name__ == '__main__':
    print('=== IOT401TC CW2: Smart Parking Optimization Simulation ===')
    print(f'Python: {sys.version.split()[0]}')
    print(f'numpy: {np.__version__}')
    print(f'Random Seed: {RANDOM_SEED}')
    if tf is not None:
        print(f'tensorflow: {tf.__version__}')
        print(f'TF oneDNN: disabled | TF deterministic: enabled | Threads: 1')
    import pandas as pd
    import sklearn
    import statsmodels
    print(f'pandas: {pd.__version__} | sklearn: {sklearn.__version__} | statsmodels: {statsmodels.__version__}')

    data_path = get_data_path()
    print(f'\nData source: {data_path}')

    results = run_all(data_path)
    generate_all_figures(results)
    export_results_csv(results)

    print('\n=== Simulation Complete ===')
    base = os.path.dirname(__file__)
    print(f'  Figures: {os.path.join(base, "output", "figures")}')
    print(f'  Results: {os.path.join(base, "output", "results")}')
