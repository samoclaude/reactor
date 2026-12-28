# YOLOX-nano (Megvii, Apache 2.0) → data/look.json + look.bin: оставлен только класс «человек», веса в половинной точности.
# python yolo.py yolox_nano.onnx
import onnx, numpy as np, json, sys, os
from onnx import numpy_helper as nh
g = onnx.load(sys.argv[1]).graph; W = {i.name: nh.to_array(i) for i in g.initializer}; at = lambda n: {a.name: onnx.helper.get_attribute_value(a) for a in n.attribute}
ops, bins, off, al, ids = [], [], 0, {}, {}
def nid(n): return ids.setdefault(al.get(n, n), len(ids))
def put(a):
    global off; a = np.ascontiguousarray(a, np.float16).ravel(); bins.append(a.tobytes()); o = off; off += a.size; return o
nid('images'); sig = {}; heads = []; first = True
for n in g.node:
    t, i, o = n.op_type, list(n.input), n.output[0]; A = at(n)
    if t in ('Slice', 'Constant', 'Reshape', 'Transpose'): continue
    if t == 'Conv':
        w, b = W[i[1]].astype(np.float32), W[i[2]].astype(np.float32); gr = A.get('group', 1); s = A['strides'][0]; p = A['pads'][0]; x = i[0]
        if first: # Focus и первая свёртка 3×3 вместе — это одна свёртка 6×6 с шагом 2; заодно вход RGB вместо BGR
            q = np.zeros((w.shape[0], 3, 6, 6), np.float32)
            for j, (r, c) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))): q[:, ::-1, r::2, c::2] = w[:, j * 3:j * 3 + 3]
            w, s, p, x, first = q, 2, 2, 'images', False
        if w.shape[0] == 80: w, b = w[:1], b[:1]
        dw = int(gr > 1); assert not dw or gr == w.shape[0] == w.shape[0]; k = w.transpose(2, 3, 0, 1) if dw else w.transpose(2, 3, 1, 0); ops.append(['d' if dw else 'c', nid(o), nid(x), *k.shape, s, p, put(k), put(b)])
    elif t == 'Sigmoid': sig[o] = i[0]
    elif t == 'Mul': a, b = i; x = a if sig.get(b) == a else b; assert sig[b if x == a else a] == x; ops.append(['s', nid(o), nid(x)])
    elif t == 'Add': ops.append(['a', nid(o), nid(i[0]), nid(i[1])])
    elif t == 'MaxPool': ops.append(['m', nid(o), nid(i[0]), A['kernel_shape'][0]])
    elif t == 'Resize': ops.append(['u', nid(o), nid(i[0])])
    elif t == 'Concat':
        if any(x in sig for x in i): heads.append([nid(sig.get(x, x)) for x in i])
        elif A['axis'] == 1 and not first: ops.append(['k', nid(o), *[nid(x) for x in i]])
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data'); json.dump({'ops': ops, 'heads': heads}, open(f'{D}/look.json', 'w'), separators=(',', ':')); open(f'{D}/look.bin', 'wb').write(b''.join(bins)); print(len(ops), heads, off, os.path.getsize(f'{D}/look.bin'))
