import numpy as np
from shared.components.graphs import function_graph

def sine_wave(*, amplitude=1.0, frequency=1.0, phase=0.0, x_range=(0, 6, 1),
              y_range=(-2, 2, 1)):
    return function_graph(lambda x: amplitude * np.sin(2*np.pi*frequency*x + phase),
                          x_range=x_range, y_range=y_range)
