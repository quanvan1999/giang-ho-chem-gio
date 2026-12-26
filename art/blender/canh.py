"""Ghép sân khấu trong Blender."""
import math

import bpy

import san_khau as sk
from blender_cau import thanh_vat, vat_lieu


def bo(ten):
    c = bpy.data.collections.new(ten)
    bpy.context.scene.collection.children.link(c)
    return c


def dung_san_khau():
    c = bo("san_khau")
    toon, phang = vat_lieu("mau_phang", kieu="toon"), vat_lieu("nen_giay", kieu="phang")
    vat = {"dat": thanh_vat("dat", sk.mat_dat(), [toon], bo_suu_tap=c)}
    for ten, ham in (("troi", sk.nen_troi), ("nui", sk.nen_nui), ("may", sk.nen_may)):
        vat[ten] = thanh_vat(ten, ham(), [phang], vien=0, bo_suu_tap=c, bong=False)
    for ten, k, vt, xoay, co in sk.bay_bien():
        nho = ten.startswith(("chen", "bi_kip", "chong", "dia"))
        o = thanh_vat(ten, k, [toon], vien=0.0062 if nho else 0.0095, bo_suu_tap=c)
        o.location, o.rotation_euler, o.scale = vt, (0, 0, math.radians(xoay)), (co,) * 3
        vat[ten] = o
    return vat
