"""Hai hàm dùng chung cho bài kiểm glb nữ, giống trong kiem_glb.py (file đó chạy ngay khi import nên không import được)."""
import json
import struct
from pathlib import Path

import bpy
from mathutils import Quaternion

DAY = Path(__file__).resolve().parent


def nap(tep):
    cu = set(bpy.data.objects), set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=str(DAY / "glb" / tep))
    return [o for o in bpy.data.objects if o not in cu[0]], [a for a in bpy.data.actions if a not in cu[1]]


def kiem_truc(tep):
    """Trong GLB, vat_L và vat_R lúc nghỉ phải trùng trục thế giới: nhờ vậy web gắn kiếm, súng vào bằng biến đổi đơn vị."""
    b = tep.read_bytes()
    N = json.loads(b[20 : 20 + struct.unpack("<I", b[12:16])[0]])["nodes"]
    cha = {c: i for i, n in enumerate(N) for c in n.get("children", [])}
    for i, n in enumerate(N):
        if n["name"] in ("vat_L", "vat_R"):
            q, k = Quaternion(), i
            while k is not None:
                x, y, z, w = N[k].get("rotation", (0, 0, 0, 1))
                q, k = Quaternion((w, x, y, z)) @ q, cha.get(k)
            assert q.angle < 1e-3 or abs(q.angle - 6.28318) < 1e-3, (n["name"], q)
    print("TRUC", tep.name, "vat_L, vat_R trùng trục thế giới: đạt")
