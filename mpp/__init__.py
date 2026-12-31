import importlib as _importlib
import os as _os
import subprocess as _subprocess
import sys as _sys

# Prefer a copy already installed next to this package.
this_dir = _os.path.dirname(__file__)
py_bin = _sys.executable
_lib_dir = _os.path.join(this_dir, 'lib')
if _lib_dir not in _sys.path:
    _sys.path.insert(0, _lib_dir)

try:
    import numpy as np
except ModuleNotFoundError as error:
    if error.name != 'numpy':
        raise
    print('mpp: requirements missing. performing first time setup.')
    _subprocess.run(
        [py_bin, '-m', 'pip', 'install', '--target', _lib_dir, 'numpy'],
        check=True,
    )
    _importlib.invalidate_caches()
    import numpy as np

# TODO: think about approach for pure python... just bundle directly?
# import flask

# some simple numpy test code
print('numpy test:')
arr2d = np.array([[1, 2, 3], [4, 5, 6], [7, 8, 9]])
print(arr2d)
print(arr2d[0, 1])
