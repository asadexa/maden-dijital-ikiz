# Tünel hattının ölçekten sonraki adımları
set -e
PY=.venv/Scripts/python.exe
$PY -c "
import sys; sys.path.insert(0,'tunel')
import numpy as np, yol
y=yol.yukle(taze=True); print('yol uzunluğu %.1f m, ölçek kayması %.2f -> %.2f'%(np.linalg.norm(np.diff(y['C'],axis=0),axis=1).sum(), y['s'][0]/np.median(y['s']), y['s'][-1]/np.median(y['s'])))"
$PY tunel/yogun_stereo.py
$PY tunel/yerlestir_ust.py
$PY -u tunel/esnek.py
