# -*- coding: utf-8 -*-
"""
SUEPA — Simplified Unified Electrophoresis Photo Annotator

凝胶电泳 / Western blot 照片的交互式标注与测量工具。

功能：
  1. 启动时在脚本所在文件夹中选择任意图片（也可用 --src 指定）；
     默认直接使用原图；需要时可加 --rectify 自动提取凝胶区域（透视校正），
     加 --flip 水平左右翻转；
  2. 从左到右点击泳道中心，自动编号；任意泳道都可以按 m 设为 / 取消 Marker；
  3. 点击条带上、下边缘，计算条带中心到加样参考线的距离与条带厚度；
     Marker 泳道可连续测量任意多条带，按 Enter / n 结束本泳道；
  4. 按 k 可为 Marker 泳道输入各条带的分子量（kDa 或 bp），
     在图片最左/最右侧自动生成分子量标尺（仅用于靠近边缘的 Marker 泳道）；
  5. 由 Marker 的距离–分子量关系自动换算其余条带的表观分子量
     （范围内分段对数线性插值，范围外全局线性外推）；
  6. 按 l 进入命名模式：点击条带后输入名称，可勾选是否显示计算分子量，
     并选择标注在图像左侧、右侧或就近一侧；
  7. 右侧“显示图层”可逐项勾选输出内容，预设“测量图 / 论文图 / 极简”，
     保存时使用当前勾选；
  8. 按 t 标注指示剂前沿（dye front）：在整幅图上画一条线，
     并显示它到加样参考线的距离；
  9. 按 c 框选裁剪，之后只显示裁剪范围内的图像；
 10. 输出标注图 PNG + 长表 CSV（一条带一行，Marker 多条带不会互相覆盖）；
 11. 进阶灰度分析（GelPy 引擎）：条带积分 / Gaussian / EMG / 平顶 /
     Pseudo-Voigt，背景中位数 / 局部线性 / 滚动最小值，自动 RI；
 12. 右侧“步骤切换”条和顶部流程标签可自由跳转，随时回到③补标条带；
     进阶结果支持 CSV / JSON / Excel / Markdown / 框图 / profile 多格式导出；
 13. 顶部“帮助 / F1”打开分主题帮助窗口。

用法：
    python suepa.py                  # 弹窗选择文件夹里的图片
    python suepa.py --src 图.tif      # 直接指定图片
    python suepa.py --rectify        # 自动提取凝胶区域（透视校正）
    python suepa.py --rectify --flip # 提取后再水平翻转
    python suepa.py --manual-corners # 手动点四角（隐含 --rectify）
    python suepa.py --demo           # 无交互，用预设示例看输出效果

    # 给已有测量结果补加分子量标尺（不用重新点泳道/条带）：
    python suepa.py --from-csv 4-8_Merge_lane_measurements.csv \
        --marker-kda "180,130,100,70,55,40,35"

    # 打开已有结果继续手动补充（例如按 t 补指示剂前沿）：
    python suepa.py --from-csv 4-8_Merge_lane_measurements.csv --edit

交互按键：
    左键单击   参考线步骤：设定加样参考线；
               泳道步骤：添加泳道中心；
               条带步骤：点当前泳道条带的上/下边缘；点其他泳道可切换泳道
    Enter / n  参考线步骤：用图像上边缘 y=0；
               泳道步骤：结束添加，进入条带测量；
               条带步骤：完成当前泳道，进入下一条（最后一条不会自动保存）
    m          把当前（或最后添加的）泳道设为 / 取消 Marker
    k          为当前 Marker 泳道输入各条带的分子量（kDa 或 bp）
    s          跳过当前泳道（无可见条带）
    b          上一条泳道
    z          撤销当前泳道最后添加的一条带
    d          清空当前泳道的所有条带
    f          重新设定加样参考线（已有测量结果会自动重算距离）
    t          标注指示剂前沿（dye front），点击其所在水平位置
    c          框选裁剪：拖出矩形后 Enter，只显示框选范围内的图像
    l          进入 / 退出条带命名模式；点击条带输入名称
    Delete     命名模式下删除所选条带的名称
    q          先保存（可继续调整显示图层），再按 q 关闭
    h / ?      显示 / 隐藏按键说明
    Esc        关闭说明 / 退出命名模式 / 取消未完成的上边缘
    滚轮        以鼠标位置为中心缩放；方向键平移；r 适应窗口

输出（保存在脚本所在文件夹，前缀默认取图片文件名）：
    <前缀>_gel.png                  实际用于标注的图（未翻转；供 --from-csv 还原）
    <前缀>_gel_flipped.png          实际用于标注的图（已翻转）
    <前缀>_lane_annotated.png       最终标注图
    <前缀>_lane_measurements.csv    测量长表：每条带一行
    <前缀>_advanced.csv / .json / .xlsx / _report.md
                                    进阶灰度分析结果（多格式）
    <前缀>_advanced_boxes.png       进阶条带框图
    <前缀>_advanced_profiles.png    进阶 lane profile 图

CSV 列：
    lane_index, label, lane_name, is_marker, band_index, band_count,
    x_center_px, x_left_px, x_right_px,
    y_top_px, y_bottom_px, y_center_px,
    thickness_px, thickness_value,
    distance_px, distance_value, marker_kda,
    estimated_kda, mw_extrapolated, band_name, label_side, label_show_mw,
    label_color, dye_front_px, dye_front_value,
    img_x0_px, img_y0_px, img_w_px, img_h_px, unit, mw_unit, note
    （img_* 记录应用内裁剪区域，--from-csv/--edit 时据此精确复位）

    同一泳道有多条带时，band_index 按从上到下的顺序编号；
    thickness_value / distance_value 的单位由 unit 列给出（通常为 mm）；
    marker_kda 为该条带对应的分子量（单位见 mw_unit），仅 Marker 泳道填写；
    estimated_kda 为由 Marker 换算出的表观分子量，mw_extrapolated=1 表示
    超出 Marker 覆盖范围、由全局拟合外推；lane_name 是手动泳道名（空表示
    自动编号）；band_name / label_side / label_show_mw / label_color 记录
    条带名称标注（含文字与箭头颜色），--from-csv 时会恢复。
"""

import argparse
import csv
import os
import sys
import textwrap
import time

__version__ = "0.5.1"

import cv2
import numpy as np

try:
    import suepa_quant
except Exception:                     # 模块缺失时仍可用基础功能
    suepa_quant = None

import matplotlib

# --demo 不需要 GUI；打包后的窗口程序显式用 TkAgg，避免 PyInstaller
# 把后端固定成 Agg 导致双击后只闪一下。
if "--demo" in sys.argv:
    matplotlib.use("Agg")
elif getattr(sys, "frozen", False):
    try:
        matplotlib.use("TkAgg")
    except Exception:
        pass

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

try:
    import tkinter as tk
    from tkinter import ttk
    import tkinter.font as tkfont
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure
except Exception:  # 没有 Tk 时仍允许 --demo / --from-csv
    tk = None
    ttk = None
    tkfont = None
    FigureCanvasTkAgg = None
    Figure = None

plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei", "SimHei", "SimSun", "Arial Unicode MS", "DejaVu Sans"
]
plt.rcParams["axes.unicode_minus"] = False

if getattr(sys, "frozen", False):
    # PyInstaller onefile: __file__ 在临时解包目录，输出应落在 exe 所在文件夹
    BASE = os.path.dirname(os.path.abspath(sys.executable))
else:
    BASE = os.path.dirname(os.path.abspath(__file__))
IMAGE_EXTS = (".tif", ".tiff", ".png", ".jpg", ".jpeg", ".bmp")


def resource_path(name):
    """打包后从 _MEIPASS 取资源，开发时从脚本目录取。"""
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


# ----------------------------------------------------------------------------
# 读图 / 选图
# ----------------------------------------------------------------------------
def list_images(folder):
    try:
        names = sorted(os.listdir(folder))
    except OSError:
        return []
    return [n for n in names if n.lower().endswith(IMAGE_EXTS)]


def choose_image():
    """弹出文件选择框，默认定位到脚本所在文件夹。返回路径或 None。"""
    images = list_images(BASE)
    if images:
        print("脚本文件夹中的图片：")
        for n in images:
            print("  " + n)
    try:
        import tkinter as tk
        from tkinter import filedialog
    except Exception as exc:
        print("无法打开文件选择框（%s）。请用 --src 指定图片。" % exc)
        return None

    root = tk.Tk()
    root.withdraw()
    try:
        root.attributes("-topmost", True)
    except Exception:
        pass
    root.update()
    path = filedialog.askopenfilename(
        parent=root,
        title="选择要标注的图片",
        initialdir=BASE,
        filetypes=[
            ("图像文件", "*.tif *.tiff *.png *.jpg *.jpeg *.bmp"),
            ("TIFF", "*.tif *.tiff"),
            ("PNG / JPG", "*.png *.jpg *.jpeg"),
            ("所有文件", "*.*"),
        ],
    )
    root.destroy()
    return path or None


def read_image(path):
    # 用 imdecode + fromfile，避免 Windows 下中文路径导致 cv2.imread 失败
    try:
        data = np.fromfile(path, dtype=np.uint8)
        raw = cv2.imdecode(data, cv2.IMREAD_UNCHANGED)
    except Exception:
        raw = None
    if raw is None:
        sys.exit("无法读取图像: %s" % path)
    if raw.dtype != np.uint8:
        raw = cv2.normalize(raw, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    if raw.ndim == 2:
        gray = raw
        color = cv2.cvtColor(raw, cv2.COLOR_GRAY2BGR)
    else:
        color = raw[:, :, :3].copy()
        gray = cv2.cvtColor(color, cv2.COLOR_BGR2GRAY)
    return gray, color


# ----------------------------------------------------------------------------
# 找凝胶四角 / 透视校正 / 翻转
# ----------------------------------------------------------------------------
def _runs(idx, minlen):
    """把一维索引数组切成连续段，保留长度 >= minlen 的段。"""
    if len(idx) == 0:
        return []
    out = []
    s = p = idx[0]
    for v in idx[1:]:
        if v == p + 1:
            p = v
        else:
            if p - s + 1 >= minlen:
                out.append((s, p))
            s = p = v
    if p - s + 1 >= minlen:
        out.append((s, p))
    return out


def _fallback_corners(H, W):
    """这张图的经验四角（仅在自动检测失败时使用）。"""
    return np.float32([
        [0.222 * W, 0.381 * H],
        [0.750 * W, 0.394 * H],
        [0.746 * W, 0.790 * H],
        [0.200 * W, 0.785 * H],
    ])


def detect_corners(gray):
    """用亮区边缘拟合四条边，求交点；返回 (4x2 float32, 是否自动检测成功)。"""
    H, W = gray.shape
    bw = gray > 150

    xs = np.arange(int(0.25 * W), int(0.75 * W))
    top, bot = [], []
    for x in xs:
        rr = _runs(np.where(bw[:, x])[0], 30)
        if not rr:
            continue
        top.append((x, rr[0][0]))
        bot.append((x, rr[-1][1]))

    ys = np.arange(int(0.45 * H), int(0.75 * H))
    left, right = [], []
    for y in ys:
        rr = _runs(np.where(bw[y, :])[0], 30)
        if not rr:
            continue
        left.append((y, rr[0][0]))
        right.append((y, rr[-1][1]))

    if min(len(top), len(bot), len(left), len(right)) < 10:
        return _fallback_corners(H, W), False

    mt, bt = np.polyfit(np.array(top)[:, 0], np.array(top)[:, 1], 1)
    mb, bb = np.polyfit(np.array(bot)[:, 0], np.array(bot)[:, 1], 1)
    ml, bl = np.polyfit(np.array(left)[:, 0], np.array(left)[:, 1], 1)
    mr, br = np.polyfit(np.array(right)[:, 0], np.array(right)[:, 1], 1)

    def inter(m1, b1, m2, b2):
        # y = m1 x + b1 ; x = m2 y + b2
        x = (m2 * b1 + b2) / (1.0 - m2 * m1)
        y = m1 * x + b1
        return (x, y)

    TL = inter(mt, bt, ml, bl)
    TR = inter(mt, bt, mr, br)
    BR = inter(mb, bb, mr, br)
    BL = inter(mb, bb, ml, bl)
    pts = np.float32([TL, TR, BR, BL])

    ok = (TL[0] < TR[0] and BL[0] < BR[0] and
          TL[1] < BL[1] and TR[1] < BR[1])
    if (not ok) or cv2.contourArea(pts) < 0.08 * W * H:
        return _fallback_corners(H, W), False
    return pts, True


def pick_corners(gray):
    """手动点四角：左上 -> 右上 -> 右下 -> 左下。"""
    fig, ax = plt.subplots(figsize=(10, 8))
    ax.imshow(gray, cmap="gray")
    ax.set_title("依次点击凝胶四角：左上 → 右上 → 右下 → 左下", fontsize=11)
    ax.set_axis_off()
    fig.canvas.draw()
    pts = plt.ginput(4, timeout=0, show_clicks=True)
    plt.close(fig)
    if len(pts) != 4:
        sys.exit("需要点击 4 个角。")
    return np.float32(pts)


def clean_edges(im, width=2, thresh=200):
    """去掉最外圈的黑色细边。"""
    out = im.copy()
    for sl in [np.s_[0:width, :], np.s_[-width:, :],
               np.s_[:, 0:width], np.s_[:, -width:]]:
        reg = out[sl]
        mask = reg < thresh
        if mask.any():
            reg[mask] = 245
    return out


def clean_corners(im):
    """把四角的黑色/阴影填成白底（左上角靠近 Marker 条带，范围小一些）。"""
    out = im.copy()
    H, W = im.shape[:2]
    specs = [
        (0, 50, 0, 50, 170),          # 左上
        (0, 75, W - 75, W, 180),      # 右上
        (H - 60, H, 0, 60, 180),      # 左下
        (H - 60, H, W - 60, W, 180),  # 右下
    ]
    for y0, y1, x0, x1, thresh in specs:
        reg = out[y0:y1, x0:x1]
        mask = reg < thresh
        if mask.any():
            reg[mask] = 245
    return out


def clean_border(im, thresh=150):
    """从四角泛洪，把与边框相连的暗色背景填白；不碰内部条带。"""
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY) if im.ndim == 3 else im
    dark = (g < thresh).astype(np.uint8)
    h, w = dark.shape
    ff = dark.copy()
    for sx, sy in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        if ff[sy, sx]:
            mask = np.zeros((h + 2, w + 2), np.uint8)
            cv2.floodFill(ff, mask, (sx, sy), 2)
    out = im.copy()
    out[ff == 2] = 245
    return out


def rectify(gray, color, src, out_w=1200, flip=True):
    """透视校正成矩形并（默认）水平翻转。返回 (gray, color, H, 原始平均高度px)。"""
    TL, TR, BR, BL = src
    wt = np.linalg.norm(TR - TL)
    wb = np.linalg.norm(BR - BL)
    hl = np.linalg.norm(BL - TL)
    hr = np.linalg.norm(BR - TR)
    H = int(round(out_w * (hl + hr) / (wt + wb)))
    H = max(300, min(H, 2000))

    dst = np.float32([[0, 0], [out_w, 0], [out_w, H], [0, H]])
    M = cv2.getPerspectiveTransform(src, dst)

    g = cv2.warpPerspective(gray, M, (out_w, H),
                            flags=cv2.INTER_CUBIC, borderValue=255)
    c = cv2.warpPerspective(color, M, (out_w, H),
                            flags=cv2.INTER_CUBIC,
                            borderValue=(255, 255, 255))
    if flip:
        g = cv2.flip(g, 1)
        c = cv2.flip(c, 1)
    g = clean_edges(g, 6, 210)
    c = clean_edges(c, 6, 210)
    g = clean_corners(g)
    c = clean_corners(c)
    g = clean_border(g, 150)
    c = clean_border(c, 150)
    return g, c, H, (hl + hr) / 2.0


def compute_mm_per_px(avg_h_orig, out_h, orig_h, capture_h_mm=120.0):
    """按仪器元数据“拍摄面积 12x15 cm”估算纵向 mm/px。"""
    mm_per_px_orig = capture_h_mm / float(orig_h)
    return avg_h_orig * mm_per_px_orig / float(out_h)


# ----------------------------------------------------------------------------
# 数据模型
# ----------------------------------------------------------------------------
class GelModel:
    """泳道、Marker 标记与条带测量结果。

    bands: lane_index -> [band, ...]（按添加顺序；绘制/导出时按 y 从上到下排序）
    band:  top/bottom/center（px）, thick_px/val, dist_px/val
    band_labels: band_uid -> {'text', 'side', 'show_mw'}，条带名称标注
    """

    def __init__(self, width, scale, unit):
        self.W = float(width)
        self.scale = float(scale)   # 每个像素对应的物理量（mm 或 px）
        self.unit = unit            # "mm" 或 "px"
        self.ref_y = 0.0
        self.dye_front = None       # 指示剂前沿（dye front）的 y 像素坐标
        # 应用内裁剪的矩形 (x0, y0, x1, y1)，相对保存的凝胶图
        # （<前缀>_gel_flipped.png 或 <前缀>_gel.png）；None 表示整图
        self.crop_rect = None
        self.lanes = []             # [{'x': float, 'marker': bool}, ...]
        self.bands = {}             # lane_index -> [band, ...]
        self.skipped = set()        # 明确标记为“无条带”的泳道
        self.marker_kda = {}        # lane_index -> [分子量, ...]，单位见 mw_unit
        self.mw_unit = "kDa"        # "kDa"（蛋白）或 "bp"（核酸）
        self.band_labels = {}       # band_uid -> 名称标注
        self.lane_labels = {}       # lane_index -> 手动泳道名（空表示用自动编号）
        self._next_uid = 1

    def auto_labels(self):
        """按 Marker/样本自动生成泳道标签（M / M1 / 1 / 2 ...）。"""
        n_marker = sum(1 for l in self.lanes if l["marker"])
        out = []
        s = m = 0
        for l in self.lanes:
            if l["marker"]:
                m += 1
                out.append("M" if n_marker == 1 else "M%d" % m)
            else:
                s += 1
                out.append(str(s))
        return out

    def labels(self):
        """渲染用泳道标签：手动名称优先，否则用自动编号。"""
        auto = self.auto_labels()
        return [self.lane_labels.get(i, auto[i])
                for i in range(len(auto))]

    def bounds(self, i):
        xs = [l["x"] for l in self.lanes]
        n = len(xs)
        if n == 1:
            return max(0.0, xs[0] - 50.0), min(self.W, xs[0] + 50.0)
        if i == 0:
            if self.lanes[0]["marker"]:
                left = 0.0
            else:
                left = max(0.0, xs[0] - (xs[1] - xs[0]) / 2.0)
        else:
            left = (xs[i - 1] + xs[i]) / 2.0
        if i == n - 1:
            if self.lanes[-1]["marker"]:
                right = self.W
            else:
                right = min(self.W, xs[-1] + (xs[-1] - xs[-2]) / 2.0)
        else:
            right = (xs[i] + xs[i + 1]) / 2.0
        return left, right

    # -- 条带 -------------------------------------------------------------
    def add_band(self, i, top, bottom):
        top, bottom = sorted((float(top), float(bottom)))
        center = (top + bottom) / 2.0
        uid = self._next_uid
        self._next_uid += 1
        self.bands.setdefault(i, []).append({
            "uid": uid,
            "top": top,
            "bottom": bottom,
            "center": center,
            "thick_px": bottom - top,
            "thick_val": (bottom - top) * self.scale,
            "dist_px": center - self.ref_y,
            "dist_val": (center - self.ref_y) * self.scale,
        })
        self.skipped.discard(i)
        # 条带数量变了，原先的分子量对应关系失效
        self.marker_kda.pop(i, None)
        return self.bands[i][-1]

    def pop_band(self, i):
        if self.bands.get(i):
            b = self.bands[i].pop()
            self.band_labels.pop(b.get("uid"), None)
            if not self.bands[i]:
                del self.bands[i]
            self.marker_kda.pop(i, None)
            return b
        return None

    def clear_bands(self, i):
        for b in self.bands.get(i, []):
            self.band_labels.pop(b.get("uid"), None)
        self.bands.pop(i, None)
        self.skipped.discard(i)
        self.marker_kda.pop(i, None)

    def remove_band(self, i, uid):
        """删除指定 uid 的条带（不要求是最后一条），并清掉它的名称。"""
        bs = self.bands.get(i, [])
        for idx, b in enumerate(bs):
            if b.get("uid") == uid:
                bs.pop(idx)
                self.band_labels.pop(uid, None)
                self.marker_kda.pop(i, None)   # 条带数变了，旧 kDa 对齐失效
                if not bs:
                    self.bands.pop(i, None)
                    if not self.lanes[i]["marker"]:
                        self.skipped.add(i)
                return b
        return None

    def band_by_uid(self, uid):
        """按 uid 查条带，返回 (lane_index, band) 或 (None, None)。"""
        if uid is None:
            return None, None
        for i, bs in self.bands.items():
            for b in bs:
                if b.get("uid") == uid:
                    return i, b
        return None, None

    # -- 分子量换算 -------------------------------------------------------
    def marker_points(self):
        """返回 Marker 的 [(距离, kDa), ...]，按距离排序。

        同一距离上的多个 Marker 取几何平均，避免重复点。
        """
        pts = []
        for i, l in enumerate(self.lanes):
            if not l["marker"]:
                continue
            vals = self.marker_kda.get(i)
            bs = sorted(self.bands.get(i, []), key=lambda b: b["center"])
            if not vals or len(vals) != len(bs):
                continue
            for b, v in zip(bs, vals):
                if v and v > 0:
                    pts.append((float(b["dist_val"]), float(v)))
        if not pts:
            return []
        grouped = {}
        for d, v in pts:
            grouped.setdefault(round(d, 6), []).append(v)
        out = []
        for d in sorted(grouped):
            vs = grouped[d]
            out.append((d, float(np.exp(np.mean(np.log(vs))))))
        return out

    def estimate_kda(self, dist_val):
        """由 Marker 的距离–kDa 关系估算表观分子量。

        Marker 覆盖范围内：log10(kDa) 对距离做分段线性插值；
        范围外：用全局线性拟合外推。
        返回 (kDa 或 None, 是否外推)。
        """
        pts = self.marker_points()
        if len(pts) < 2:
            return None, False
        xs = np.array([p[0] for p in pts], dtype=float)
        ys = np.log10(np.array([p[1] for p in pts], dtype=float))
        d = float(dist_val)
        # 条带距离与 Marker 距离来自同一组数据，浮点误差可能差一点点；
        # 在端点容差内直接夹到范围内，避免 Marker 自己被判成外推。
        tol = 1e-6
        if xs[0] - tol <= d <= xs[-1] + tol:
            d = float(np.clip(d, xs[0], xs[-1]))
            j = int(np.searchsorted(xs, d, side="right"))
            j = max(1, min(j, len(xs) - 1))
            x0, x1 = xs[j - 1], xs[j]
            if x1 == x0:
                return float(10 ** ys[j - 1]), False
            t = (d - x0) / (x1 - x0)
            return float(10 ** (ys[j - 1] + t * (ys[j] - ys[j - 1]))), False
        slope, intercept = np.polyfit(xs, ys, 1)
        return float(10 ** (slope * d + intercept)), True

    def fit_standard_curve(self):
        """对 Marker 的距离–log10(kDa) 做全局线性拟合。

        返回 dict（points/slope/intercept/r2/n）或 None（Marker 不足）。
        这是常规“标准曲线”法；estimate_kda 的分段插值仍保留作为更细的估计。
        """
        pts = self.marker_points()
        if len(pts) < 2:
            return None
        xs = np.array([p[0] for p in pts], dtype=float)
        ys = np.log10(np.array([p[1] for p in pts], dtype=float))
        slope, intercept = np.polyfit(xs, ys, 1)
        pred = slope * xs + intercept
        ss_res = float(np.sum((ys - pred) ** 2))
        ss_tot = float(np.sum((ys - np.mean(ys)) ** 2))
        r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 1.0
        return {
            "points": pts,
            "slope": float(slope),
            "intercept": float(intercept),
            "r2": float(r2),
            "n": len(pts),
        }

    def estimate_kda_fit(self, dist_val):
        """按全局标准曲线计算表观分子量，返回 (kDa, 是否超出 Marker 范围)。"""
        fit = self.fit_standard_curve()
        if fit is None:
            return None, False
        d = float(dist_val)
        kda = float(10 ** (fit["slope"] * d + fit["intercept"]))
        xs = [p[0] for p in fit["points"]]
        tol = 1e-6
        return kda, (d < min(xs) - tol or d > max(xs) + tol)

    def set_marker_kda(self, i, values):
        """values 按条带从上到下；数量必须与已测条带数一致。"""
        vals = [float(v) for v in values]
        if not vals or len(vals) != len(self.bands.get(i, [])):
            return False
        if any(v <= 0 for v in vals):
            return False
        self.marker_kda[i] = vals
        return True

    def set_ref(self, y):
        """重设参考线，并重算所有已测条带的距离。"""
        self.ref_y = float(y)
        for bs in self.bands.values():
            for b in bs:
                b["dist_px"] = b["center"] - self.ref_y
                b["dist_val"] = b["dist_px"] * self.scale


def parse_kda(text):
    """解析分子量输入：逗号/空格/分号分隔，返回 float 列表。"""
    if not text:
        return []
    t = (text.replace("，", ",").replace("；", ",").replace(";", ",")
         .replace("\t", ",").replace(" ", ","))
    vals = []
    for p in t.split(","):
        p = p.strip()
        if p:
            vals.append(float(p))
    return vals


def apply_kda_values(model, text, quiet=False, only_missing=False):
    """把一组 kDa 值应用到条带数恰好相同的所有 Marker 泳道。"""
    vals = parse_kda(text)
    if not vals:
        return 0
    applied = 0
    for i, l in enumerate(model.lanes):
        if only_missing and i in model.marker_kda:
            continue
        if l["marker"] and model.set_marker_kda(i, vals):
            applied += 1
    if not quiet:
        if applied:
            print("已为 %d 个 Marker 泳道设置分子量：%s %s"
                  % (applied, ", ".join("%g" % v for v in vals),
                     model.mw_unit))
        else:
            counts = ["%s:%d 条" % (model.labels()[i],
                                    len(model.bands.get(i, [])))
                      for i, l in enumerate(model.lanes)
                      if l["marker"]
                      and not (only_missing and i in model.marker_kda)]
            if counts:
                print("警告：没有 Marker 泳道的条带数与输入的 %d 个分子量一致"
                      "（%s）。" % (len(vals), "，".join(counts)))
    return applied


# ----------------------------------------------------------------------------
# 显示图层
# ----------------------------------------------------------------------------
DISPLAY_OPTIONS = [
    ("lane_numbers", "泳道编号", True),
    ("lane_dividers", "泳道分隔线", True),
    ("ref_line", "加样参考线", True),
    ("measure_boxes", "测量框", True),
    ("measure_arrows", "测量箭头", True),
    ("distances", "距离数字", True),
    ("marker_ruler", "Marker 分子量标尺", True),
    ("marker_distances", "Marker 距离数字", True),
    ("band_names", "条带名称", True),
    ("band_mw", "名称旁分子量", True),
    ("all_band_mw", "所有条带分子量", True),
    ("labels_inside", "名称在图片内", True),
    ("dye_front", "指示剂前沿", True),
    ("scale_bar", "比例尺", True),
    ("title", "图顶标题", True),
]


def default_display_options():
    return {k: v for k, _, v in DISPLAY_OPTIONS}


PAPER_OPTIONS = default_display_options()
PAPER_OPTIONS.update({
    "all_band_mw": False,
    "lane_dividers": False,
    "ref_line": False,
    "measure_boxes": False,
    "measure_arrows": False,
    "distances": False,
    "marker_distances": False,
    "dye_front": False,
    "scale_bar": False,
    "title": False,
})

MINIMAL_OPTIONS = default_display_options()
MINIMAL_OPTIONS.update({
    "all_band_mw": False,
    "lane_dividers": False,
    "ref_line": False,
    "measure_boxes": False,
    "measure_arrows": False,
    "distances": False,
    "marker_distances": False,
    "band_mw": False,
    "dye_front": False,
    "scale_bar": False,
    "title": False,
})


def format_kda(v):
    """显示用分子量：≥10 取整，<10 保留一位小数。"""
    if v is None:
        return ""
    if v >= 10:
        return "%.0f" % v
    return "%.1f" % v


def compute_gray_stats(rgb_bgr, model):
    """测量每条带的灰度统计。

    以泳道内、所有条带之外的像素中位数作为背景；条带均值低于背景视为
    暗带（signal = 背景 - 均值），高于背景视为亮带。返回 uid -> dict。
    """
    if rgb_bgr is None:
        return {}
    gray = cv2.cvtColor(rgb_bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    H, W = gray.shape[:2]
    out = {}
    for i, l in enumerate(model.lanes):
        bs = sorted(model.bands.get(i, []), key=lambda b: b["center"])
        if not bs:
            continue
        left, right = model.bounds(i)
        x0 = int(max(0, np.floor(left)))
        x1 = int(min(W, np.ceil(right)))
        if x1 <= x0:
            continue
        lane = gray[:, x0:x1]
        mask = np.ones(lane.shape[0], dtype=bool)
        for b in bs:
            y0 = int(max(0, np.floor(b["top"])))
            y1 = int(min(H, np.ceil(b["bottom"])))
            mask[y0:y1] = False
        bg = float(np.median(lane[mask])) if mask.any() else float(np.median(lane))
        for b in bs:
            y0 = int(max(0, np.floor(b["top"])))
            y1 = int(min(H, np.ceil(b["bottom"])))
            roi = gray[y0:y1, x0:x1]
            if roi.size == 0:
                continue
            mean = float(roi.mean())
            mn = float(roi.min())
            mx = float(roi.max())
            if mean <= bg:
                signal = bg - mean
                polarity = "dark"
            else:
                signal = mean - bg
                polarity = "light"
            out[b["uid"]] = {
                "mean": mean,
                "min": mn,
                "max": mx,
                "bg": bg,
                "signal": signal,
                "area": int(roi.size),
                "integrated": float(signal * roi.size),
                "polarity": polarity,
            }
    return out


# ----------------------------------------------------------------------------
# 绘制
# ----------------------------------------------------------------------------
def draw_gel(ax, rgb_bgr, model, final=False, cur=-1, hover=-1,
             pending_top=None, opts=None, selected_uid=None,
             hover_uid=None):
    if opts is None:
        opts = default_display_options()
    lane_fs = float(opts.get("lane_font_size", 8.0))
    band_fs = float(opts.get("band_font_size", 6.5))
    H, W = rgb_bgr.shape[:2]
    scale, unit = model.scale, model.unit
    ax.imshow(cv2.cvtColor(rgb_bgr, cv2.COLOR_BGR2RGB),
              origin="upper", interpolation="nearest")

    labels = model.labels()
    n_lane = len(model.lanes)

    # 当前泳道 / 悬停泳道高亮
    if not final and 0 <= cur < n_lane:
        left, right = model.bounds(cur)
        ax.add_patch(Rectangle((left, 0), right - left, H,
                               facecolor="#FFD54F", edgecolor="none",
                               alpha=0.14, zorder=1.4))
    if not final and 0 <= hover < n_lane and hover != cur:
        left, right = model.bounds(hover)
        ax.add_patch(Rectangle((left, 0), right - left, H,
                               facecolor="#64B5F6", edgecolor="none",
                               alpha=0.10, zorder=1.3))

    # 加样参考线（只画在凝胶范围内）
    if opts.get("ref_line", True):
        ax.plot([0, W], [model.ref_y, model.ref_y], color="#1f77b4",
                ls=(0, (6, 3)), lw=0.9, zorder=3)
        if not final:
            ax.text(4, model.ref_y + 4, "加样参考线", color="#1f77b4",
                    fontsize=7, ha="left", va="bottom", zorder=6,
                    bbox=dict(boxstyle="round,pad=0.12", fc="white",
                              ec="none", alpha=0.75))

    # 指示剂前沿（dye front）：横贯整幅图的一条线
    dye = getattr(model, "dye_front", None)
    if opts.get("dye_front", True) and dye is not None:
        dye = float(dye)
        ax.plot([0, W], [dye, dye], color="#00796B", ls=(0, (2, 2)),
                lw=1.3 if final else 1.6, zorder=6)
        d_val = (dye - model.ref_y) * model.scale
        ax.text(W - 6, dye - 2,
                "dye front  %.1f %s" % (d_val, model.unit),
                color="#00695C", fontsize=6.5 if final else 8,
                ha="right", va="bottom", zorder=6,
                bbox=dict(boxstyle="round,pad=0.12", fc="white",
                          ec="none", alpha=0.8))

    # 泳道分隔线与编号
    for i, l in enumerate(model.lanes):
        left, right = model.bounds(i)
        if opts.get("lane_dividers", True):
            ax.axvline(left, color="0.5", ls=":", lw=0.7, zorder=2)
            if i == n_lane - 1:
                ax.axvline(right, color="0.5", ls=":", lw=0.7, zorder=2)
        if opts.get("lane_numbers", True):
            # 纯展示模式（没有测量框/距离数字）默认黑色无底框，
            # 更接近论文图；测量模式默认红色提示。用户可选黑/白/红。
            detail = (opts.get("measure_boxes", True)
                      or opts.get("distances", True))
            lane_color = (opts.get("lane_color")
                          or ("red" if detail else "black"))
            lc = lane_color.lower()
            bbox_fc = "#222222" if lc in ("#ffffff", "white") else "white"
            ax.text(l["x"], 8 if final else 14, labels[i],
                    color=lane_color,
                    fontsize=(lane_fs if final
                              else max(8.0, lane_fs + 4.0)),
                    ha="center", va="top", zorder=6,
                    bbox=(dict(boxstyle="round,pad=0.12", fc=bbox_fc,
                               ec="none", alpha=0.75) if detail else None))

    # 测量结果
    for i, l in enumerate(model.lanes):
        bs = sorted(model.bands.get(i, []), key=lambda b: b["center"])
        left, right = model.bounds(i)
        cx = l["x"]

        if not bs:
            if opts.get("distances", True) and (not l["marker"]) \
                    and (final or i in model.skipped):
                ax.text(cx, H * 0.55, "n.d.", color="0.45",
                        fontsize=7 if final else 10,
                        ha="center", va="center", zorder=5)
            continue

        multi = len(bs) > 1
        for k, b in enumerate(bs):
            if opts.get("measure_boxes", True):
                ax.add_patch(Rectangle(
                    (left, b["top"]), right - left, b["bottom"] - b["top"],
                    fill=False, edgecolor="red", lw=0.8, zorder=4))
                ax.plot([left, right], [b["center"], b["center"]],
                        color="red", lw=0.7, zorder=4)

            if opts.get("measure_arrows", True) and not multi:
                ax.annotate(
                    "", xy=(cx, b["center"]), xytext=(cx, model.ref_y),
                    arrowprops=dict(arrowstyle="<->", color="red", lw=0.8,
                                    shrinkA=0, shrinkB=0), zorder=4)

            # 所有非 Marker 条带自动显示计算分子量（可在显示图层关闭）
            if opts.get("all_band_mw", True) and not l["marker"]:
                lab = model.band_labels.get(b.get("uid"))
                named = (lab and opts.get("band_names", True)
                         and lab.get("show_mw")
                         and opts.get("band_mw", True))
                if not named:
                    est, extrap = model.estimate_kda(b["dist_val"])
                    if est is not None:
                        mw_txt = "%s %s %s" % (
                            "~" if extrap else "≈", format_kda(est),
                            model.mw_unit)
                        y_txt = b["top"] - 4
                        va = "bottom"
                        if y_txt < 12:
                            y_txt = b["bottom"] + 4
                            va = "top"
                        ax.text(cx, y_txt, mw_txt, color="#0D47A1",
                                fontsize=(band_fs if final
                                          else max(8.0, band_fs + 1.5)),
                                ha="center", va=va, zorder=7,
                                bbox=dict(boxstyle="round,pad=0.06",
                                          fc="white", ec="none",
                                          alpha=0.75))

            show_dist = opts.get("distances", True)
            if l["marker"]:
                show_dist = show_dist and opts.get("marker_distances", True)
            if not show_dist:
                continue

            txt = ("%.1f" % b["dist_val"]) if final \
                else ("%.1f %s" % (b["dist_val"], unit))

            if l["marker"] or multi:
                # Marker / 多条带：数字放在泳道内靠近分隔线的一侧，
                # 避免条带之间互相压字
                if left < W * 0.5:
                    tx, ha = right - 4, "right"
                else:
                    tx, ha = left + 4, "left"
                if multi:
                    txt = "%d: %s" % (k + 1, txt)
                ax.text(tx, b["center"], txt,
                        color="red", fontsize=5.5 if final else 8,
                        ha=ha, va="center", zorder=7,
                        bbox=dict(boxstyle="round,pad=0.08", fc="white",
                                  ec="none", alpha=0.82))
            else:
                # 普通泳道：数字标在条带下方
                ax.text(cx, b["bottom"] + (10 if not final else 6), txt,
                        color="red", fontsize=7 if final else 10,
                        ha="center", va="top", zorder=6,
                        bbox=dict(boxstyle="round,pad=0.12", fc="white",
                                  ec="none", alpha=0.75))

    # 正在标记的条带上边缘
    if pending_top is not None:
        ax.plot([0, W], [pending_top, pending_top], color="orange",
                lw=1.0, zorder=5)

    # Marker 分子量标尺：边缘 Marker 画在图像外侧，中间 Marker 画在泳道旁边
    M = 0.10 * W
    kda_items = []
    for i, l in enumerate(model.lanes):
        bs = sorted(model.bands.get(i, []), key=lambda b: b["center"])
        vals = model.marker_kda.get(i)
        if not (l["marker"] and vals and len(vals) == len(bs) and bs):
            continue
        left, right = model.bounds(i)
        side_opt = opts.get("marker_ruler_side", "auto")
        if side_opt == "left":
            side, x_anchor = "left", 0.0
        elif side_opt == "right":
            side, x_anchor = "right", W
        elif side_opt == "lane":
            if l["x"] < 0.5 * W:
                side, x_anchor = "lane_l", left
            else:
                side, x_anchor = "lane_r", right
        elif l["x"] <= 0.15 * W:
            side, x_anchor = "left", 0.0
        elif l["x"] >= 0.85 * W:
            side, x_anchor = "right", W
        elif l["x"] < 0.5 * W:
            # 左半边的 Marker 往左画，避免盖住右侧样品泳道
            side, x_anchor = "lane_l", left
        else:
            side, x_anchor = "lane_r", right
        for k, b in enumerate(bs):
            kda_items.append((side, x_anchor, b["center"], vals[k]))

    fs_kda = 6.5 if final else 8
    if opts.get("marker_ruler", True):
        unit_labeled = set()
        for side, x_anchor, y, v in kda_items:
            if side == "left":
                ax.plot([-0.45 * M, 0], [y, y], color="0.2", lw=0.6,
                        zorder=6)
                ax.text(-0.52 * M, y, "%g" % v, ha="right", va="center",
                        fontsize=fs_kda, color="black", zorder=6)
            elif side == "right":
                ax.plot([W, W + 0.45 * M], [y, y], color="0.2", lw=0.6,
                        zorder=6)
                ax.text(W + 0.52 * M, y, "%g" % v, ha="left", va="center",
                        fontsize=fs_kda, color="black", zorder=6)
            elif side == "lane_r":
                ax.plot([x_anchor, x_anchor + 0.30 * M], [y, y],
                        color="0.2", lw=0.6, zorder=6)
                ax.text(x_anchor + 0.36 * M, y, "%g" % v,
                        ha="left", va="center", fontsize=fs_kda,
                        color="black", zorder=8)
            else:  # lane_l
                ax.plot([x_anchor - 0.30 * M, x_anchor], [y, y],
                        color="0.2", lw=0.6, zorder=6)
                ax.text(x_anchor - 0.36 * M, y, "%g" % v,
                        ha="right", va="center", fontsize=fs_kda,
                        color="black", zorder=8)
            if side not in unit_labeled:
                unit_labeled.add(side)
                if side == "left":
                    ax.text(-0.52 * M, 10, model.mw_unit, ha="right",
                            va="top", fontsize=fs_kda, fontweight="bold",
                            color="black", zorder=6)
                elif side == "right":
                    ax.text(W + 0.52 * M, 10, model.mw_unit, ha="left",
                            va="top", fontsize=fs_kda, fontweight="bold",
                            color="black", zorder=6)
                elif side == "lane_r":
                    ax.text(x_anchor + 0.36 * M, 10, model.mw_unit,
                            ha="left", va="top", fontsize=fs_kda,
                            color="#444444", zorder=8)
                else:
                    ax.text(x_anchor - 0.36 * M, 10, model.mw_unit,
                            ha="right", va="top", fontsize=fs_kda,
                            color="#444444", zorder=8)

    # 选中 / 悬停的条带（编辑辅助，不参与输出图层开关）
    for uid, color, ls, lw in (
            (hover_uid, "#1E88E5", "-", 1.2),
            (selected_uid, "#1565C0", "--", 1.4)):
        if uid is None:
            continue
        i, b = model.band_by_uid(uid)
        if b is None:
            continue
        left, right = model.bounds(i)
        ax.add_patch(Rectangle(
            (left, b["top"]), right - left, b["bottom"] - b["top"],
            fill=False, edgecolor=color, lw=lw, ls=ls, zorder=9))

    # 条带名称（箭头标注在图像两侧）
    ruler_sides = ({s for s, _, _, _ in kda_items}
                   if opts.get("marker_ruler", True) else set())
    lab_left, lab_right = draw_band_labels(
        ax, model, opts, final, ruler_sides)

    # 比例尺
    if opts.get("scale_bar", True):
        bar_val = 5.0 if unit == "mm" else 100.0
        bar_px = bar_val / scale
        x1 = W - 18
        x0 = x1 - bar_px
        y = H - 16
        if 10 < bar_px < W * 0.35:
            ax.plot([x0, x1], [y, y], color="black",
                    lw=1.5 if final else 2.0,
                    solid_capstyle="butt", zorder=6)
            ax.text((x0 + x1) / 2.0, y - 4,
                    ("%g %s" % (bar_val, unit)),
                    ha="center", va="bottom",
                    fontsize=6 if final else 8, color="black", zorder=6,
                    bbox=dict(boxstyle="round,pad=0.1", fc="white",
                              ec="none", alpha=0.8))

    left_m = (M if (opts.get("marker_ruler", True)
                    and any(s == "left" for s, _, _, _ in kda_items)) else 0.0)
    right_m = (M if (opts.get("marker_ruler", True)
                     and any(s == "right" for s, _, _, _ in kda_items)) else 0.0)
    if opts.get("marker_ruler", True):
        for side, x_anchor, _, _ in kda_items:
            if side == "lane_l":
                left_m = max(left_m, max(0.0, 0.65 * M - x_anchor))
            elif side == "lane_r":
                right_m = max(right_m,
                              max(0.0, x_anchor + 0.65 * M - W))
    left_m = max(left_m, lab_left)
    right_m = max(right_m, lab_right)
    if final:
        ax.set_xlim(-left_m, W + right_m)
    else:
        ax.set_xlim(-M, W + M)
    ax.set_ylim(H, 0)
    ax.set_axis_off()
    if final and opts.get("title", True):
        ax.set_title("数字：条带中心到加样参考线的距离 / %s"
                     "（Marker 泳道为“序号: 距离”）" % unit,
                     fontsize=7.5, pad=4)


def draw_band_labels(ax, model, opts, final, ruler_sides):
    """在图像左/右两侧画条带名称箭头，返回 (左, 右) 需要的外边距。"""
    if not opts.get("band_names", True) or not model.band_labels:
        return 0.0, 0.0
    # imshow 已把 y 轴设为图像高度；若拿不到再用条带坐标估计。
    y0, y1 = ax.get_ylim()
    H = float(abs(y1 - y0))
    if H <= 1:
        ys_all = [b["center"] for bs in model.bands.values() for b in bs]
        H = float(max(ys_all) * 1.2) if ys_all else 1.0
    W = float(model.W)
    M = 0.10 * W

    items_by_side = {"left": [], "right": []}
    for uid, lab in model.band_labels.items():
        i, b = model.band_by_uid(uid)
        if b is None:
            continue
        side = lab.get("side", "left")
        if side not in items_by_side:
            side = "left"
        items_by_side[side].append((b["center"], i, b, lab))

    margins = {"left": 0.0, "right": 0.0}
    for side, items in items_by_side.items():
        if not items:
            continue
        items.sort(key=lambda t: t[0])
        n = len(items)
        # 名称通常是两行（名称 + 分子量），行高比单行数字大；
        # 间距按图像高度和字体大致估算，避免相邻名称叠在一起。
        gap = max(30.0, 0.120 * H)
        if n * gap > H - 2 * gap:
            ys = list(np.linspace(gap, H - gap, n))
        else:
            ys = [it[0] for it in items]
            for j in range(1, n):
                if ys[j] < ys[j - 1] + gap:
                    ys[j] = ys[j - 1] + gap
            over = ys[-1] - (H - gap)
            if over > 0:
                ys = [y - over for y in ys]
                if ys[0] < gap:
                    shift = gap - ys[0]
                    ys = [y + shift for y in ys]

        inside = bool(opts.get("labels_inside", True))
        if inside:
            # 名称画在图片内部，白底箭头压在原图上；不再需要外侧留白。
            base = 6.0
            x_text = base if side == "left" else W - base
            ha = "left" if side == "left" else "right"
            margins[side] = 0.0
        else:
            base = 1.55 * M if side in ruler_sides else 0.55 * M
            x_text = -base if side == "left" else W + base
            ha = "right" if side == "left" else "left"
            max_chars = 0
            for _, _, _, lab in items:
                first = textwrap.fill(
                    lab.get("text", ""), 18).split("\n")[0]
                max_chars = max(max_chars, len(first))
                if opts.get("band_mw", True) and lab.get("show_mw"):
                    max_chars = max(max_chars, len("~ 00.0 " + model.mw_unit))
            text_w = min(0.30 * W, 0.011 * W * max_chars + 0.03 * W)
            margins[side] = base + text_w

        for (orig_y, i, b, lab), y in zip(items, ys):
            # 箭头指向条带中心，而不是泳道边界，视觉上才像“指着这条带”
            xy = (model.lanes[i]["x"], b["center"])
            text = textwrap.fill(lab.get("text", ""), 18)
            if opts.get("band_mw", True) and lab.get("show_mw"):
                kda, extrap = model.estimate_kda(b["dist_val"])
                if kda is not None:
                    text += "\n%s %s %s" % (
                        "~" if extrap else "≈", format_kda(kda),
                        model.mw_unit)
            color = (lab.get("color") or "black")
            if inside:
                lc = color.lower()
                bbox_fc = ("#222222" if lc in ("#ffffff", "white")
                           else "white")
                bbox = dict(boxstyle="round,pad=0.18", fc=bbox_fc,
                            ec="none", alpha=0.72 if bbox_fc != "white"
                            else 0.78)
            else:
                bbox = None
            ax.annotate(
                text, xy=xy, xytext=(x_text, float(y)),
                ha=ha, va="center",
                fontsize=(float(opts.get("band_font_size", 6.5))
                          if final
                          else max(8.0,
                                   float(opts.get("band_font_size", 6.5))
                                   + 1.5)),
                color=color, zorder=8, linespacing=1.1,
                annotation_clip=False, bbox=bbox,
                arrowprops=dict(arrowstyle="->", color=color,
                                lw=0.8, shrinkA=0, shrinkB=2))
    return margins["left"], margins["right"]


# ----------------------------------------------------------------------------
# 保存结果
# ----------------------------------------------------------------------------
def save_outputs(rgb_bgr, model, out_prefix, opts=None):
    if opts is None:
        opts = default_display_options()
    H, W = rgb_bgr.shape[:2]
    png = os.path.join(BASE, out_prefix + "_lane_annotated.png")
    csv_path = os.path.join(BASE, out_prefix + "_lane_measurements.csv")

    # 最终标注图（单独的干净画布）
    fig, ax = plt.subplots(figsize=(6.4, 6.4 * H / W), dpi=300)
    draw_gel(ax, rgb_bgr, model, final=True, opts=opts)
    try:
        fig.savefig(png, dpi=300, facecolor="white",
                    bbox_inches="tight", pad_inches=0.02)
    except PermissionError:
        png = os.path.join(BASE, out_prefix + "_lane_annotated_alt.png")
        fig.savefig(png, dpi=300, facecolor="white",
                    bbox_inches="tight", pad_inches=0.02)
        print("提示：原 PNG 被占用（可能在看图软件中打开），已改写到 %s" % png)
    plt.close(fig)

    labels = model.labels()
    data_rows = []
    n_band = 0

    # 当前标注图在原始凝胶图中的位置（应用内裁剪后会非零），
    # 写入 CSV 以便下次 --from-csv / --edit 时精确复位。
    rect = getattr(model, "crop_rect", None)
    img_x0 = float(rect[0]) if rect else 0.0
    img_y0 = float(rect[1]) if rect else 0.0
    img_cols = ["%.1f" % img_x0, "%.1f" % img_y0, "%d" % W, "%d" % H]

    if model.dye_front is not None:
        dye_px_str = "%.1f" % model.dye_front
        dye_val_str = "%.2f" % ((model.dye_front - model.ref_y) * model.scale)
    else:
        dye_px_str = dye_val_str = ""
    for i, l in enumerate(model.lanes):
        left, right = model.bounds(i)
        bs = sorted(model.bands.get(i, []), key=lambda b: b["center"])
        base = [i + 1, labels[i], model.lane_labels.get(i, ""),
                int(l["marker"]), 0, len(bs),
                "%.1f" % l["x"], "%.1f" % left, "%.1f" % right]
        kda_vals = model.marker_kda.get(i)
        if kda_vals and len(kda_vals) != len(bs):
            kda_vals = None
        if bs:
            for k, b in enumerate(bs):
                kda_str = "%g" % kda_vals[k] if kda_vals else ""
                if l["marker"] and kda_vals:
                    est_str = "%.1f" % kda_vals[k]
                    extrap_str = "0"
                else:
                    est, extrap = model.estimate_kda(b["dist_val"])
                    est_str = "%.1f" % est if est is not None else ""
                    extrap_str = ("1" if extrap else "0") if est is not None else ""
                lab = model.band_labels.get(b.get("uid"))
                name_str = lab.get("text", "") if lab else ""
                side_str = lab.get("side", "") if lab else ""
                mw_str = ("1" if lab.get("show_mw") else "0") if lab else ""
                color_str = lab.get("color", "") if lab else ""
                data_rows.append(base[:4] + [k + 1, len(bs)] + base[6:] + [
                    "%.1f" % b["top"], "%.1f" % b["bottom"],
                    "%.1f" % b["center"],
                    "%.1f" % b["thick_px"], "%.2f" % b["thick_val"],
                    "%.1f" % b["dist_px"], "%.2f" % b["dist_val"],
                    kda_str, est_str, extrap_str, name_str, side_str,
                    mw_str, color_str,
                    dye_px_str, dye_val_str] + img_cols + [
                    model.unit, model.mw_unit, "ok",
                ])
                n_band += 1
        else:
            note = ("skipped" if i in model.skipped else
                    ("marker_no_band" if l["marker"] else "not_measured"))
            data_rows.append(base[:4] + [0, 0] + base[6:] + [
                "", "", "", "", "", "", "", "", "", "", "", "", "", "",
                dye_px_str, dye_val_str,
            ] + img_cols + [
                model.unit, model.mw_unit, note,
            ])

    header = [
        "lane_index", "label", "lane_name", "is_marker",
        "band_index", "band_count",
        "x_center_px", "x_left_px", "x_right_px",
        "y_top_px", "y_bottom_px", "y_center_px",
        "thickness_px", "thickness_value",
        "distance_px", "distance_value", "marker_kda",
        "estimated_kda", "mw_extrapolated", "band_name", "label_side",
        "label_show_mw", "label_color",
        "dye_front_px", "dye_front_value",
        "img_x0_px", "img_y0_px", "img_w_px", "img_h_px",
        "unit", "mw_unit", "note",
    ]
    for path in (csv_path,
                 os.path.join(BASE, out_prefix + "_lane_measurements_alt.csv")):
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.writer(f)
                w.writerow(header)
                w.writerows(data_rows)
            if path != csv_path:
                print("提示：原 CSV 被占用（可能在 Excel 中打开），已改写到 %s"
                      % path)
            csv_path = path
            break
        except PermissionError:
            continue
    else:
        print("错误：CSV 无法写入（文件被占用）。")

    print("\n已保存：")
    print("  " + png)
    print("  " + csv_path)
    print("\n测量结果（%d 条带，单位 %s）：" % (n_band, model.unit))
    print("  %-5s %-6s %6s %10s %10s %8s %10s %-16s" %
          ("lane", "type", "#band", "dist", "thick",
           model.mw_unit, "est_" + model.mw_unit, "name"))
    for i, l in enumerate(model.lanes):
        bs = sorted(model.bands.get(i, []), key=lambda b: b["center"])
        typ = "Marker" if l["marker"] else "sample"
        kda_vals = model.marker_kda.get(i)
        if kda_vals and len(kda_vals) != len(bs):
            kda_vals = None
        if not bs:
            print("  %-5s %-6s %6s %10s %10s %8s %10s %-16s" %
                  (labels[i], typ, 0, "-", "-", "-", "-", ""))
            continue
        for k, b in enumerate(bs):
            est, _ = model.estimate_kda(b["dist_val"])
            est_str = ("%g" % kda_vals[k]) if kda_vals else (
                ("%.1f" % est) if est is not None else "-")
            lab = model.band_labels.get(b.get("uid"))
            name = lab.get("text", "") if lab else ""
            print("  %-5s %-6s %6d %8.2f  %8.2f %8s %10s %-16s" %
                  (labels[i], typ, k + 1, b["dist_val"], b["thick_val"],
                   ("%g" % kda_vals[k]) if kda_vals else "-", est_str,
                   name))
    if model.dye_front is not None:
        print("\n指示剂前沿（dye front）：y=%.1f px，距加样参考线 %.2f %s"
              % (model.dye_front,
                 (model.dye_front - model.ref_y) * model.scale, model.unit))


def _gel_bbox(img_gray):
    """找出标注图中凝胶图像所占的区域（四周白边 / 标题 / kDa 标尺不算）。"""
    nonwhite = (img_gray < 240).astype(np.float32)
    rows = nonwhite.mean(axis=1)
    cols = nonwhite.mean(axis=0)
    ry = np.where(rows > 0.5)[0]
    rx = np.where(cols > 0.5)[0]
    if len(rx) < 10 or len(ry) < 10:
        return None
    return int(rx[0]), int(rx[-1]), int(ry[0]), int(ry[-1])


def guess_crop_rect(gel_bgr, ann_bgr, min_w=0.0, min_h=0.0):
    """从旧版标注图反推当时用 c 裁剪出的矩形（相对凝胶图坐标）。

    旧版 CSV 没记录裁剪区域，但 *_lane_annotated.png 本身就是
    “裁剪后的图 + 标注”。抹掉红色标注后与凝胶图做多尺度匹配即可。
    返回 (x0, y0, x1, y1) 或 None。
    """
    g = cv2.cvtColor(gel_bgr, cv2.COLOR_BGR2GRAY)
    bb = _gel_bbox(cv2.cvtColor(ann_bgr, cv2.COLOR_BGR2GRAY))
    if bb is None:
        return None
    gx0, gx1, gy0, gy1 = bb
    sub = ann_bgr[gy0:gy1 + 1, gx0:gx1 + 1]
    if sub.size == 0:
        return None
    sg = cv2.cvtColor(sub, cv2.COLOR_BGR2GRAY).astype(np.float32)
    b, gg, r = cv2.split(sub.astype(np.int16))
    # 红/蓝标注线与白底文字框会干扰匹配，做掩膜
    bad = ((((r - gg) > 60) & (r > 120)) | (sg > 245)).astype(np.uint8)
    bad = cv2.dilate(bad, np.ones((5, 5), np.uint8))
    keep = ((1 - bad) * 255).astype(np.uint8)
    if (keep > 0).mean() < 0.4:
        return None

    def hp(img):
        return img - cv2.GaussianBlur(img, (0, 0), 12)

    gel_hp = hp(g.astype(np.float32))
    aspect = (gy1 - gy0 + 1) / float(gx1 - gx0 + 1)
    W_gel, H_gel = g.shape[1], g.shape[0]
    w_lo = max(24, int(np.ceil(min_w)),
               int(np.ceil(min_h / max(aspect, 1e-6))))
    w_hi = min(W_gel, int(H_gel / max(aspect, 1e-6)))
    if w_hi <= w_lo + 4:
        return None

    best = (-1.0, None)
    for step in (8, 2):
        if best[1] is None:
            lo, hi = w_lo, w_hi
        else:
            w0 = best[1][2]
            lo = max(w_lo, w0 - 4 * step)
            hi = min(w_hi, w0 + 4 * step)
        for w in range(lo, hi + 1, step):
            h = int(round(w * aspect))
            if h < 8 or h > H_gel or w > W_gel:
                continue
            tpl = hp(cv2.resize(sg, (w, h), interpolation=cv2.INTER_AREA))
            m = cv2.resize(keep, (w, h), interpolation=cv2.INTER_NEAREST)
            if (m > 0).mean() < 0.4:
                continue
            res = cv2.matchTemplate(gel_hp, tpl, cv2.TM_CCORR_NORMED,
                                    mask=m)
            _, mx, _, ml = cv2.minMaxLoc(res)
            if mx > best[0]:
                best = (mx, (ml[0], ml[1], w, h))
    score, rect = best
    if rect is None or score < 0.12:
        return None
    x0, y0, w, h = rect
    x0 = max(0, min(x0, W_gel - w))
    y0 = max(0, min(y0, H_gel - h))
    print("从标注图恢复裁剪区域：x=%d..%d, y=%d..%d（匹配度 %.2f）"
          % (x0, x0 + w, y0, y0 + h, score))
    return x0, y0, x0 + w, y0 + h


def load_from_csv(csv_path, crop_override=None):
    """从已有的 *_lane_measurements.csv 还原模型和凝胶图，便于补加 kDa 标尺。"""
    csv_path = os.path.abspath(csv_path)
    with open(csv_path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        sys.exit("CSV 为空: %s" % csv_path)

    base = os.path.basename(csv_path)
    suffix = "_lane_measurements.csv"
    prefix = (base[:-len(suffix)] if base.endswith(suffix)
              else os.path.splitext(base)[0])

    candidates = []
    for folder in (os.path.dirname(csv_path), BASE):
        candidates.append(os.path.join(folder, prefix + "_gel_flipped.png"))
        candidates.append(os.path.join(folder, prefix + "_gel.png"))
    img_path = next((p for p in candidates if os.path.isfile(p)), None)
    if img_path is None:
        sys.exit("找不到与 CSV 对应的凝胶图（%s_gel_flipped.png）。"
                 "请把 CSV 和凝胶图放在同一文件夹，或重新运行测量。"
                 % prefix)
    color = cv2.imdecode(np.fromfile(img_path, dtype=np.uint8),
                         cv2.IMREAD_COLOR)
    if color is None:
        sys.exit("无法读取凝胶图: %s" % img_path)
    H, W = color.shape[:2]

    grouped = {}
    for r in rows:
        try:
            li = int(r["lane_index"])
        except (KeyError, TypeError, ValueError):
            continue
        grouped.setdefault(li, []).append(r)
    if not grouped:
        sys.exit("CSV 中没有有效的 lane_index。")

    scale, unit = 1.0, "mm"
    refs, scales = [], []
    for r in rows:
        try:
            dpx = float(r["distance_px"])
            dval = float(r["distance_value"])
        except (KeyError, TypeError, ValueError):
            continue
        if dpx:
            refs.append(float(r["y_center_px"]) - dpx)
            scales.append(abs(dval / dpx))
            unit = (r.get("unit") or "mm").strip() or "mm"
    if not refs:
        sys.exit("CSV 中没有可用的 distance_px/distance_value 列。")
    ref_y = float(np.median(refs))
    scale = float(np.median(scales))

    # ---- 应用内裁剪区域：新版 CSV 有记录，旧版从标注图反推 ----
    def _f(row, key):
        try:
            return float((row.get(key) or "").strip())
        except (TypeError, ValueError):
            return None

    crop = None
    if crop_override:
        crop = tuple(int(v) for v in crop_override)
        print("使用手动指定的裁剪区域：x=%d..%d, y=%d..%d"
              % (crop[0], crop[2], crop[1], crop[3]))
    else:
        cx0 = _f(rows[0], "img_x0_px")
        cy0 = _f(rows[0], "img_y0_px")
        cw = _f(rows[0], "img_w_px")
        ch = _f(rows[0], "img_h_px")
        if None not in (cx0, cy0, cw, ch) and cw > 0 and ch > 0:
            # 记录的矩形必须落在当前凝胶图范围内，否则说明这张图
            # 本身已经是裁剪后的图（此时无需再裁）
            if (cx0 + cw <= W and cy0 + ch <= H
                    and (cx0, cy0, cw, ch) != (0.0, 0.0, float(W), float(H))):
                crop = (int(round(cx0)), int(round(cy0)),
                        int(round(cx0 + cw)), int(round(cy0 + ch)))
        else:
            max_x = max_y = 0.0
            for r in rows:
                for key, target in (("x_right_px", "x"),
                                    ("y_bottom_px", "y")):
                    v = _f(r, key)
                    if v is None:
                        continue
                    if target == "x":
                        max_x = max(max_x, v)
                    else:
                        max_y = max(max_y, v)
            ann_path = next((p for p in (
                os.path.join(os.path.dirname(csv_path),
                             prefix + "_lane_annotated.png"),
                os.path.join(BASE, prefix + "_lane_annotated.png"),
                os.path.join(os.path.dirname(csv_path),
                             prefix + "_lane_annotated_alt.png"),
                os.path.join(BASE, prefix + "_lane_annotated_alt.png"),
            ) if os.path.isfile(p)), None)
            ann = None
            if ann_path:
                ann = cv2.imdecode(np.fromfile(ann_path, dtype=np.uint8),
                                   cv2.IMREAD_COLOR)
            need = max_x < 0.98 * W
            if ann is not None and not need:
                bb = _gel_bbox(cv2.cvtColor(ann, cv2.COLOR_BGR2GRAY))
                if bb is not None:
                    a_asp = (bb[3] - bb[2] + 1) / float(bb[1] - bb[0] + 1)
                    if abs(a_asp - H / float(W)) > 0.04 * (H / float(W)):
                        need = True
            if need and ann is not None:
                print("检测到旧版结果可能使用过应用内裁剪，"
                      "正在根据标注图恢复裁剪区域…")
                crop = guess_crop_rect(color, ann,
                                       min_w=max_x, min_h=max_y)
                if crop is None:
                    print("警告：无法自动恢复裁剪区域。若标注错位，"
                          "请加 --crop-rect x0,y0,x1,y1 手动指定。")
            elif need:
                print("警告：缺少标注图，无法判断旧结果是否裁剪过。"
                      "若标注错位，请加 --crop-rect x0,y0,x1,y1 手动指定。")

    if crop:
        x0, y0, x1, y1 = crop
        x0 = max(0, min(x0, W - 2))
        y0 = max(0, min(y0, H - 2))
        x1 = max(x0 + 2, min(x1, W))
        y1 = max(y0 + 2, min(y1, H))
        color = np.ascontiguousarray(color[y0:y1, x0:x1])
        H, W = color.shape[:2]
        crop = (x0, y0, x1, y1)
        print("使用裁剪区域：%dx%d（x=%d..%d, y=%d..%d）"
              % (W, H, x0, x1, y0, y1))

    model = GelModel(W, scale, unit)
    mw_unit = (rows[0].get("mw_unit") or "kDa").strip()
    if mw_unit not in ("kDa", "bp"):
        mw_unit = "kDa"
    model.mw_unit = mw_unit
    model.crop_rect = crop
    for li in sorted(grouped):
        rs = grouped[li]
        first = rs[0]
        model.lanes.append({
            "x": float(first["x_center_px"]),
            "marker": str(first.get("is_marker", "0")).strip()
                      in ("1", "True", "true"),
        })
        i = len(model.lanes) - 1
        lane_name = (first.get("lane_name") or "").strip()
        if lane_name:
            model.lane_labels[i] = lane_name
        notes = set((r.get("note") or "").strip() for r in rs)
        if "skipped" in notes:
            model.skipped.add(i)

        band_rows = [r for r in rs if (r.get("y_top_px") or "").strip()]
        for r in band_rows:
            try:
                top = float(r["y_top_px"])
                bottom = float(r["y_bottom_px"])
            except (KeyError, TypeError, ValueError):
                continue
            model.add_band(i, top, bottom)

        if "marker_kda" in rs[0]:
            kda = []
            for r in sorted(band_rows,
                            key=lambda r: float(r["y_center_px"])):
                v = (r.get("marker_kda") or "").strip()
                if v:
                    kda.append(float(v))
            if kda and len(kda) == len(model.bands.get(i, [])):
                model.marker_kda[i] = kda

        # 恢复条带名称标注（新版 CSV 才有这些列）
        for r in band_rows:
            name = (r.get("band_name") or "").strip()
            if not name:
                continue
            try:
                bi = int(r.get("band_index") or 0) - 1
            except (TypeError, ValueError):
                continue
            bs = sorted(model.bands.get(i, []), key=lambda b: b["center"])
            if 0 <= bi < len(bs):
                side = (r.get("label_side") or "left").strip() or "left"
                if side not in ("left", "right"):
                    side = "left"
                color = (r.get("label_color") or "#000000").strip()
                if not (color.startswith("#")
                        and len(color) in (4, 7)):
                    color = "#000000"
                model.band_labels[bs[bi]["uid"]] = {
                    "text": name,
                    "side": side,
                    "show_mw": (r.get("label_show_mw") or "1").strip()
                               in ("1", "True", "true"),
                    "color": color,
                }

    model.set_ref(ref_y)

    # 指示剂前沿（旧版 CSV 没有这两列，读不到就保持 None）
    dye_px = None
    for r in rows:
        v = (r.get("dye_front_px") or "").strip()
        if v:
            try:
                dye_px = float(v)
                break
            except ValueError:
                pass
    if dye_px is None:
        for r in rows:
            v = (r.get("dye_front_value") or "").strip()
            if v:
                try:
                    dye_px = ref_y + float(v) / scale
                    break
                except ValueError:
                    pass
    if dye_px is not None:
        model.dye_front = dye_px

    if sorted(grouped) != list(range(1, len(grouped) + 1)):
        print("警告：CSV 的 lane_index 不连续，已按顺序重建泳道。")
    print("已从 %s 还原 %d 条泳道、%d 条带（单位 %s）"
          % (base, len(model.lanes),
             sum(len(v) for v in model.bands.values()), unit))
    return model, color, prefix


# ----------------------------------------------------------------------------
# 交互界面
# ----------------------------------------------------------------------------
HELP_TEXT = """SUEPA 操作说明
────────────────────────────
左键：设定参考线 / 添加泳道中心 / 点条带上、下边缘
      在条带步骤点击其他泳道，可直接切换到该泳道
      在命名模式点击条带，输入名称与是否显示分子量
Enter / n：完成当前泳道，进入下一条
           最后一条泳道不会再自动保存，确认后按 q
m：把当前泳道设为 / 取消 Marker
k：输入当前 Marker 泳道各条带的分子量（kDa 或 bp）
   保存（q）时也会自动询问尚未填写的边缘 Marker
l：进入 / 退出条带命名模式
Delete：命名模式下删除所选条带的名称
s：跳过当前泳道（无条带）
b：上一条泳道
z：撤销当前泳道最后一条带
d：清空当前泳道所有条带
f：重新设定加样参考线（自动重算距离）
t：标注指示剂前沿（dye front）：点击其水平位置
c：框选裁剪，之后只显示框选范围内的图像
q：先保存（可继续调整显示图层），再按 q 关闭
r：适应窗口；滚轮缩放；方向键平移
h / ?：关闭本说明
────────────────────────────
右侧标签页：
  图片处理：裁剪（框选）/ 应用 / 取消；水平翻转
  显示图层：逐项勾选 + 测量图 / 论文图 / 极简预设
  编辑 / 撤销：上一条、完成、跳过、撤销泳道；撤销/清空条带；
               删除条带（点选）、重设参考线；返回编辑
  条带标注：指示剂前沿（点击/删除/按距离输入）；
            条带列表（点行选中，填名称、侧别、是否显示分子量）
  Marker / 定量：选泳道、设为/取消 Marker、输入各条带 kDa 或 bp；
            标准曲线（距离–log10(分子量) 拟合）、拟合/插值分子量、
            条带灰度（平均/最小/最大/背景/净信号/面积）
  输出：保存 PNG/CSV、适应窗口、关闭
所有操作都有按钮；键盘快捷键仍可用。Marker 可连续测多条带。"""


HELP_SECTIONS = [
    ("快速开始", """1. 打开 SUEPA，选择图片（或用 --src 指定）。
2. ① 点加样参考线；直接按 Enter 用 y=0。
3. ② 从左到右点每条泳道的中心。
4. ③ 点条带的上、下边缘；点其他泳道可切换。
5. ④ 在 Marker / 定量里填 Marker 分子量。
6. ⑤ 命名条带；⑥ 输出，保存 PNG / CSV。

任何一步都可以点右侧“步骤切换”条或顶部流程标签跳转；
完成全部流程后仍可回到 ③ 补标漏掉的条带。"""),
    ("步骤切换", """右侧常驻“步骤切换”条，顶部流程标签也可点击：
  ① 参考线  ② 泳道  ③ 条带  ④ Marker  ⑤ 命名  ⑥ 输出

- 完成全部流程后点 ③，可回到条带步骤补标；已有泳道和条带不会丢失。
- ① 重设参考线后，所有距离会自动重算。
- ② 目前只能把新泳道追加到最右侧；点在已有泳道左侧会提示。
- ④ / ⑥ 只是切换到对应标签页，不改变已标注内容。
- 裁剪、指示剂、删除、命名等临时模式会先安全退出，再进入目标步骤。"""),
    ("条带与泳道", """- 泳道按从左到右追加；点已有泳道左侧会提示顺序错误。
- 一条带需要点上、下边缘各一次；只点一次不会生成。
- 条带步骤点其他泳道，可直接切到该泳道继续标。
- Enter / n：完成当前泳道，进入下一条。
- s：跳过当前泳道；b：上一条；z：撤销最后一条带；d：清空本泳道。
- m：设为 / 取消 Marker；k：输入 Marker 各条带分子量。
- 最上面一条带没有“上一条带”，它的上边界是 profile 起点，不是带间谷。"""),
    ("Marker 与定量", """- 单位可选 kDa（蛋白）或 bp（核酸）。
- 选择 Marker 泳道，按从上到下输入每条带的数值；数量必须等于条带数。
- 标准曲线：距离–log10(分子量) 线性拟合，给出方程和 R²。
- 同时给出全局拟合分子量和相邻 Marker 分段插值分子量；
  超出 Marker 范围的拟合值带 ~。
- 基础灰度：平均 / 最小 / 最大 / 背景 / 净信号 / 面积。"""),
    ("进阶灰度分析", """入口：Marker / 定量 → 进阶灰度分析（GelPy 引擎）…

- 拟合模型：面积积分 / Gaussian / EMG / 平顶 / Pseudo-Voigt。
- 背景：条带外中位数 / 局部线性 / 滚动最小值。
- RI 目标：每泳道最上方条带 / 当前选中条带。
- 高级选项：泳道宽度、平滑、背景锚点、拟合窗口、饱和阈值、
  极性（暗带 / 亮带）、RI 分母、合并相邻带、固定 T 窗口。
- RI = 目标带 / 分母；同时给积分版和拟合版。
- R² < 0.8 自动回退积分，模型列标 fallback。
- 饱和条带（暗带最小灰度低 / 亮带最大灰度高）只能作相对比较。
- 结果表里 T = 目标带；RI 列在拟合面积后面。"""),
    ("导出与格式", """- 输出页“保存 PNG / CSV”：主标注图 + 测量长表。
- 输出页“导出进阶定量结果…”：CSV / JSON / Excel / Markdown /
  条带框图 PNG / lane profile PNG，可多选。
- 可自选输出文件夹和文件名前缀；默认写到程序所在文件夹。
- Excel 需要 openpyxl；缺失时该格式自动禁用。
- 文件被 Excel / 看图软件占用时，会提示或写到 _alt 文件。"""),
    ("快捷键", """h / ?：快速说明浮层；F1：打开本帮助窗口
Enter / n：完成当前泳道；m：Marker；k：分子量
l：命名模式；s：跳过；b：上一条；z：撤销带；d：清空泳道
f：重设参考线；t：指示剂前沿；c：框选裁剪
q：保存并退出；r：适应窗口；滚轮缩放；方向键平移
Esc：取消 / 退出当前模式"""),
    ("常见问题", """- 保存失败 / 文件被占用：关闭 Excel、看图软件后重试；
  或使用自动生成的 _alt 文件。
- 拟合回退：该条带 R² < 0.8，可能太平 / 太弱；换 Gaussian 或平顶，
  或调整拟合窗口 / 背景锚点。
- RI 和别人不一致：先确认 T 框、下方框、RI 分母、泳道宽度是否一致；
  不同标注者的绝对 RI 不能直接比。
- 条带饱和：暗带最小灰度接近 0、亮带最大灰度接近 255；
  需要稀释或降低曝光后重跑。
- 想补中间泳道：目前只能最右侧追加；中间插入请用 CSV 重开，
  或撤销后重标。"""),
    ("关于", """SUEPA %s
Simplified Unified Electrophoresis Photo Annotator
https://github.com/HoshimiyaMukuro499/SUEPA
MIT License""" % __version__),
]


class MarkerUI:
    def __init__(self, rgb_bgr, model, out_prefix, src_path,
                 kda_arg=None, dye_front_px=None, dye_front_mm=None,
                 resume=False, opts=None):
        self.rgb = rgb_bgr
        self.model = model
        self.out_prefix = out_prefix
        self.src_path = src_path
        self.kda_arg = kda_arg
        self.H, self.W = rgb_bgr.shape[:2]

        self.state = "ref"
        self.cur = 0
        self.hover = -1
        self.pending_top = None
        self.saved = False
        self.help_visible = False
        self._dialog_closed_at = 0.0
        self._ref_return = None
        # 显示图层 / 条带命名
        self.opts = default_display_options()
        if opts:
            self.opts.update(opts)
        self.lane_color = "#000000"
        self.opts["lane_color"] = self.lane_color
        self.opts.setdefault("marker_ruler_side", "auto")
        self.opts.setdefault("lane_font_size", 8.0)
        self.opts.setdefault("band_font_size", 6.5)
        self.selected_uid = None
        self.hover_uid = None
        self._widget_guard = False
        self._state_before_names = None
        self._state_before_delete = None
        self._kda_prompted = False
        self.label_default_side = "left"
        self.name_color = "#000000"
        self.quant_window = None
        self.quant_canvas = None
        self.quant_tree = None
        self.help_window = None
        # 进阶灰度分析
        self.adv_window = None
        self.adv_tree = None
        self.adv_rows = []
        self.adv_meta = {}
        self.adv_profiles = {}
        self.adv_lanes = []
        # 应用内裁剪
        self.crop_start = None      # 拖拽起点 (x, y)
        self.crop_rect = None       # [x0, y0, x1, y1]
        self._state_before_crop = None
        # 当前图像左上角在原始凝胶图中的位置（用于记录裁剪区域）
        rect = getattr(model, "crop_rect", None)
        self._img_x0 = float(rect[0]) if rect else 0.0
        self._img_y0 = float(rect[1]) if rect else 0.0
        # 指示剂前沿（dye front）
        self._state_before_dye = None
        self._dye_front_mm = None   # --dye-front-mm 待参考线确定后换算
        if dye_front_px is not None:
            self.model.dye_front = float(dye_front_px)
        if dye_front_mm is not None:
            self._dye_front_mm = float(dye_front_mm)
        self._view_margin = 0.10 * self.W
        self.view = [-self._view_margin, self.W + self._view_margin,
                     float(self.H), 0.0]

        if resume and model.lanes:
            # 载入已有标注后继续手动编辑：直接停在测量条带步骤，
            # 用户按 t 即可补充指示剂前沿。
            self.state = "bands"
            self.cur = len(model.lanes) - 1
            self.msg = ("已载入已有标注（%d 条泳道、%d 条带）。"
                        "按 t 再点击指示剂前沿即可补标；可继续点击补测条带；"
                        "按 b 回看前一条泳道，确认后按 q 保存退出。"
                        % (len(model.lanes),
                           sum(len(v) for v in model.bands.values())))
        else:
            self.msg = ("第 1 步：点击凝胶上侧“加样参考线”的位置；"
                        "直接按 Enter 使用图像上边缘 y=0。按 h 查看全部按键。")

        if tk is None or FigureCanvasTkAgg is None:
            raise RuntimeError("需要 tkinter 和 matplotlib TkAgg 后端才能打开界面")

        self.root = tk.Tk()
        self.root.title("SUEPA %s - 凝胶标注 - %s"
                        % (__version__, os.path.basename(src_path)))
        try:
            win_w, win_h = 1360, 860
            self.root.update_idletasks()
            sw = self.root.winfo_screenwidth()
            sh = self.root.winfo_screenheight()
            win_w = min(win_w, max(1000, sw - 40))
            win_h = min(win_h, max(700, sh - 60))
            x = max(0, (sw - win_w) // 2)
            y = max(0, (sh - win_h) // 2)
            self.root.geometry("%dx%d+%d+%d" % (win_w, win_h, x, y))
            self.root.minsize(1100, 700)
        except Exception:
            pass
        self._setup_ttk_styles()

        # 窗口图标（打包时随 --add-data 附带）
        try:
            png = resource_path("suepa.png")
            ico = resource_path("suepa.ico")
            if os.path.isfile(png):
                self._icon_photo = tk.PhotoImage(file=png)
                self.root.iconphoto(True, self._icon_photo)
            elif os.path.isfile(ico):
                self.root.iconbitmap(default=ico)
        except Exception:
            pass

        # 顶部步骤栏
        self.top_bar = ttk.Frame(self.root, padding=(12, 8, 12, 4))
        self.top_bar.pack(side=tk.TOP, fill=tk.X)
        self.step_labels = []
        for i, name in enumerate(("① 加样参考线", "② 划分泳道", "③ 测量条带",
                                  "④ Marker 分子量", "⑤ 命名标注", "⑥ 输出")):
            lbl = ttk.Label(self.top_bar, text=name, style="Step.TLabel",
                            cursor="hand2")
            lbl.pack(side=tk.LEFT, padx=(0, 14))
            lbl.bind("<Button-1>",
                     lambda e, k=i + 1: self._goto_step(k))
            self.step_labels.append(lbl)
        self.file_label = ttk.Label(
            self.top_bar, text=os.path.basename(src_path),
            style="Hint.TLabel", anchor="e")
        self.file_label.pack(side=tk.RIGHT)
        ttk.Button(self.top_bar, text="帮助 / F1",
                   command=self._open_help_window).pack(
            side=tk.RIGHT, padx=(0, 10))

        # 主体：左侧画布 + 右侧原生控件面板
        self.main = ttk.Frame(self.root, padding=(8, 0, 8, 8))
        self.main.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        # 先放右侧面板，再让左侧画布占满剩余空间；否则 expand 的画布
        # 会把面板挤出窗口。
        self.panel = ttk.Frame(self.main, padding=(12, 0, 0, 0))
        self.panel.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas_frame = ttk.Frame(self.main)
        self.canvas_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.fig = Figure(figsize=(9, 6), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.fig.subplots_adjust(left=0.01, right=0.99,
                                 top=0.99, bottom=0.01)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.canvas_frame)

        # 底部状态栏与快捷键提示：先占住底部，再让画布填满剩余空间。
        self.status_var = tk.StringVar(value=self.msg)
        self.status_label = ttk.Label(
            self.canvas_frame, textvariable=self.status_var,
            style="Status.TLabel", anchor="w", justify=tk.LEFT,
            wraplength=1000, padding=(10, 8))
        self.status_label.pack(side=tk.BOTTOM, fill=tk.X)
        self.hint_label = ttk.Label(
            self.canvas_frame,
            text="h 帮助 · l 命名 · c 裁剪 · 滚轮缩放 · 方向键平移",
            style="Hint.TLabel", anchor="w", padding=(10, 2))
        self.hint_label.pack(side=tk.BOTTOM, fill=tk.X)
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH,
                                         expand=True)
        self.canvas_frame.bind("<Configure>",
                               self._on_canvas_frame_configure)

        # 帮助浮层（仍画在画布上，避免额外弹窗遮挡操作）
        self.help_text = self.fig.text(
            0.5, 0.5, HELP_TEXT, fontsize=11, ha="center", va="center",
            linespacing=1.6, visible=False, zorder=200,
            bbox=dict(boxstyle="round,pad=0.7", fc="white",
                      ec="#555555", alpha=0.97))

        self._build_panel()

        self.canvas.mpl_connect("button_press_event", self.on_click)
        self.canvas.mpl_connect("button_release_event", self.on_release)
        self.canvas.mpl_connect("key_press_event", self.on_key)
        self.canvas.mpl_connect("scroll_event", self.on_scroll)
        self.canvas.mpl_connect("motion_notify_event", self.on_motion)
        self.root.protocol("WM_DELETE_WINDOW", self._on_window_close)
        self.root.bind("<F1>", lambda e: self._open_help_window())

        self._refresh_band_tree()
        self._refresh_marker_ui()
        self._refresh_quant_summary()
        self._update_hud()
        self.redraw()
        self.root.mainloop()

    # -- 辅助 -------------------------------------------------------------
    def _lane_at(self, x):
        for i in range(len(self.model.lanes)):
            left, right = self.model.bounds(i)
            if left <= x <= right:
                return i
        return -1

    def _cur_label(self):
        if not self.model.lanes:
            return "-"
        return self.model.labels()[self.cur]

    # -- 右侧原生控件面板 -------------------------------------------------
    def _setup_ttk_styles(self):
        style = ttk.Style(self.root)
        for theme in ("vista", "winnative", "clam"):
            if theme in style.theme_names():
                style.theme_use(theme)
                break
        families = set(tkfont.families(self.root))
        self.ui_font = "Microsoft YaHei UI"
        for name in ("Microsoft YaHei UI", "Microsoft YaHei", "Segoe UI"):
            if name in families:
                self.ui_font = name
                break
        base = (self.ui_font, 11)
        style.configure(".", font=base)
        style.configure("TLabel", font=base)
        style.configure("TCheckbutton", font=base)
        style.configure("TButton", font=base, padding=(8, 4))
        style.configure("TLabelframe.Label",
                        font=(self.ui_font, 11, "bold"))
        style.configure("Step.TLabel", font=(self.ui_font, 10),
                        foreground="#777777")
        style.configure("StepCurrent.TLabel",
                        font=(self.ui_font, 10, "bold"),
                        foreground="#C00000")
        style.configure("StepDone.TLabel", font=(self.ui_font, 10),
                        foreground="#2E7D32")
        style.configure("Hint.TLabel", font=(self.ui_font, 9),
                        foreground="#777777")
        style.configure("Status.TLabel", font=(self.ui_font, 11),
                        background="#F5F5F5", foreground="#222222")

    def _on_canvas_frame_configure(self, event):
        try:
            self.status_label.configure(
                wraplength=max(300, event.width - 20))
        except Exception:
            pass

    def _build_panel(self):
        # 常驻的步骤切换条：任何步骤都能直接跳回去补标，不必线性走一遍。
        step_box = ttk.LabelFrame(self.panel, text="步骤切换（可随时跳转）",
                                  padding=(6, 4))
        step_box.pack(fill=tk.X, pady=(0, 6))
        for i, text in enumerate(("① 参考线", "② 泳道", "③ 条带",
                                  "④ Marker", "⑤ 命名", "⑥ 输出")):
            ttk.Button(step_box, text=text, takefocus=False,
                       command=lambda k=i + 1: self._goto_step(k)).grid(
                row=i // 2, column=i % 2, sticky="ew", padx=2, pady=2)
        for c in range(2):
            step_box.columnconfigure(c, weight=1)

        self.notebook = ttk.Notebook(self.panel)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # 1) 图片处理
        self.image_tab = ttk.Frame(self.notebook, padding=(10, 10))
        self.notebook.add(self.image_tab, text="图片处理")
        ttk.Button(self.image_tab, text="裁剪（框选）",
                   command=self.start_crop).pack(fill=tk.X, pady=3)
        ttk.Button(self.image_tab, text="应用裁剪",
                   command=self.apply_crop).pack(fill=tk.X, pady=3)
        ttk.Button(self.image_tab, text="取消裁剪",
                   command=self.cancel_crop).pack(fill=tk.X, pady=3)
        ttk.Separator(self.image_tab).pack(fill=tk.X, pady=8)
        ttk.Button(self.image_tab, text="水平翻转图片",
                   command=self._ui_flip_image).pack(fill=tk.X, pady=3)
        ttk.Separator(self.image_tab).pack(fill=tk.X, pady=8)
        ttk.Button(self.image_tab, text="打开已有标注继续编辑（CSV）",
                   command=self._ui_open_saved).pack(fill=tk.X, pady=3)
        ttk.Label(self.image_tab,
                  text="裁剪：点“裁剪（框选）”后拖矩形，再点“应用裁剪”。\n"
                       "翻转会镜像泳道并重新从左到右编号。\n"
                       "继续编辑：选择 *_lane_measurements.csv；"
                       "同文件夹需有对应的 _gel_flipped.png 或 _gel.png。",
                  style="Hint.TLabel", wraplength=240,
                  justify=tk.LEFT).pack(fill=tk.X, pady=(8, 0))

        # 2) 显示图层
        self.display_tab = ttk.Frame(self.notebook, padding=(10, 10))
        self.notebook.add(self.display_tab, text="显示图层")
        self.opts_vars = {}
        for key, label, _ in DISPLAY_OPTIONS:
            var = tk.BooleanVar(value=bool(self.opts[key]))
            cb = ttk.Checkbutton(
                self.display_tab, text=label, variable=var,
                command=lambda k=key, v=var: self._on_layer_var(k, v))
            cb.pack(anchor="w", pady=0)
            self.opts_vars[key] = var
        ttk.Separator(self.display_tab).pack(fill=tk.X, pady=(8, 6))
        preset = ttk.Frame(self.display_tab)
        preset.pack(fill=tk.X)
        preset.columnconfigure(0, weight=1)
        preset.columnconfigure(1, weight=1)
        preset_buttons = [("测量图", self._preset_measure),
                          ("论文图", self._preset_paper),
                          ("极简", self._preset_minimal),
                          ("全部显示", self._show_all_layers)]
        for i, (text, cmd) in enumerate(preset_buttons):
            ttk.Button(preset, text=text, command=cmd).grid(
                row=i // 2, column=i % 2, sticky="ew", padx=2, pady=2)
        ttk.Button(preset, text="全部隐藏",
                   command=self._hide_all_layers).grid(
            row=2, column=0, columnspan=2, sticky="ew", padx=2, pady=2)
        font_row = ttk.Frame(self.display_tab)
        font_row.pack(fill=tk.X, pady=(8, 0))
        font_row.columnconfigure(1, weight=1)
        ttk.Label(font_row, text="泳道字号").grid(
            row=0, column=0, sticky="w")
        self.lane_font_var = tk.StringVar(
            value="%g" % self.opts.get("lane_font_size", 8.0))
        lane_spin = ttk.Spinbox(
            font_row, from_=5, to=24, width=4,
            textvariable=self.lane_font_var, command=self._on_font_size)
        lane_spin.grid(row=0, column=1, sticky="w", padx=2, pady=1)
        lane_spin.bind("<Return>", lambda e: self._on_font_size())
        ttk.Label(font_row, text="条带字号").grid(
            row=1, column=0, sticky="w")
        self.band_font_var = tk.StringVar(
            value="%g" % self.opts.get("band_font_size", 6.5))
        band_spin = ttk.Spinbox(
            font_row, from_=5, to=24, width=4,
            textvariable=self.band_font_var, command=self._on_font_size)
        band_spin.grid(row=1, column=1, sticky="w", padx=2, pady=1)
        band_spin.bind("<Return>", lambda e: self._on_font_size())
        ttk.Button(font_row, text="应用",
                   command=self._on_font_size).grid(
            row=0, column=2, rowspan=2, sticky="ns", padx=4)
        ttk.Label(self.display_tab,
                  text="勾选立即预览；保存时使用当前勾选。",
                  style="Hint.TLabel", wraplength=240,
                  justify=tk.LEFT).pack(fill=tk.X, pady=(8, 0))

        # 2) 编辑 / 撤销
        self.edit_tab = ttk.Frame(self.notebook, padding=(10, 10))
        self.notebook.add(self.edit_tab, text="编辑 / 撤销")

        lane_box = ttk.LabelFrame(self.edit_tab, text="泳道", padding=(8, 6))
        lane_box.pack(fill=tk.X, pady=(0, 8))
        self._grid_buttons(lane_box, [
            ("上一条泳道", self._ui_prev_lane),
            ("完成本泳道", self._ui_next_lane),
            ("跳过本泳道", self._ui_skip_lane),
            ("撤销上一条泳道", self._ui_undo_lane),
        ])

        band_box = ttk.LabelFrame(self.edit_tab, text="条带", padding=(8, 6))
        band_box.pack(fill=tk.X, pady=(0, 8))
        self._grid_buttons(band_box, [
            ("撤销最后一条带", self._ui_undo_band),
            ("清空本泳道", self._ui_clear_lane),
            ("取消未完成条带", self._ui_cancel_pending),
            ("删除条带（点选）", self.start_delete_band),
            ("重设参考线", self._ui_reset_ref),
            ("指示剂前沿", self._ui_start_dye),
        ])

        name_box = ttk.LabelFrame(self.edit_tab, text="条带名称",
                                  padding=(8, 6))
        name_box.pack(fill=tk.X, pady=(0, 8))
        self._grid_buttons(name_box, [
            ("标注条带（l）", self.start_naming),
            ("删除所选名称", self._on_delete_label_clicked),
        ])

        ttk.Button(self.edit_tab, text="返回编辑（已完成后）",
                   command=self._ui_resume_editing).pack(
            fill=tk.X, pady=(4, 0))

        # 4) 条带标注：指示剂前沿 + 条带列表 + 名称表单
        self.annot_tab = ttk.Frame(self.notebook, padding=(10, 10))
        self.notebook.add(self.annot_tab, text="条带标注")

        lane_box = ttk.LabelFrame(self.annot_tab, text="泳道名称",
                                  padding=(8, 6))
        lane_box.pack(fill=tk.X, pady=(0, 8))
        lane_row = ttk.Frame(lane_box)
        lane_row.pack(fill=tk.X)
        ttk.Label(lane_row, text="泳道序号：").pack(side=tk.LEFT)
        self.lane_name_var = tk.StringVar()
        self.lane_name_combo = ttk.Combobox(
            lane_row, textvariable=self.lane_name_var,
            state="readonly", width=6)
        self.lane_name_combo.pack(side=tk.LEFT, padx=4)
        self.lane_name_combo.bind(
            "<<ComboboxSelected>>", self._on_lane_name_selected)
        name_row = ttk.Frame(lane_box)
        name_row.pack(fill=tk.X, pady=(4, 0))
        ttk.Label(name_row, text="名称：").pack(side=tk.LEFT)
        self.lane_name_entry_var = tk.StringVar()
        ttk.Entry(name_row, textvariable=self.lane_name_entry_var).pack(
            side=tk.LEFT, fill=tk.X, expand=True, padx=4)
        lane_btns = ttk.Frame(lane_box)
        lane_btns.pack(fill=tk.X, pady=(4, 0))
        ttk.Button(lane_btns, text="应用名称",
                   command=self._apply_lane_name).pack(
            side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        ttk.Button(lane_btns, text="恢复自动",
                   command=self._reset_lane_name).pack(
            side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        lane_color_row = ttk.Frame(lane_box)
        lane_color_row.pack(fill=tk.X, pady=(4, 0))
        ttk.Label(lane_color_row, text="名称颜色：").pack(side=tk.LEFT)
        self.lane_color_var = tk.StringVar(value=self.lane_color)
        for text, val in (("黑", "#000000"), ("白", "#FFFFFF"),
                          ("红", "#C00000")):
            ttk.Radiobutton(
                lane_color_row, text=text, value=val,
                variable=self.lane_color_var,
                command=self._on_lane_color).pack(side=tk.LEFT, padx=3)

        mw_box = ttk.LabelFrame(self.annot_tab, text="分子量显示",
                                padding=(8, 6))
        mw_box.pack(fill=tk.X, pady=(0, 8))
        mw_row = ttk.Frame(mw_box)
        mw_row.pack(fill=tk.X)
        self.marker_ruler_var = tk.BooleanVar(
            value=bool(self.opts.get("marker_ruler", True)))
        self.all_band_mw_var = tk.BooleanVar(
            value=bool(self.opts.get("all_band_mw", True)))
        ttk.Checkbutton(
            mw_row, text="Marker 标尺", variable=self.marker_ruler_var,
            command=self._on_mw_display).pack(side=tk.LEFT)
        ttk.Checkbutton(
            mw_row, text="所有条带分子量", variable=self.all_band_mw_var,
            command=self._on_mw_display).pack(side=tk.LEFT, padx=(8, 0))
        side_row = ttk.Frame(mw_box)
        side_row.pack(fill=tk.X, pady=(4, 0))
        ttk.Label(side_row, text="标尺位置：").pack(side=tk.LEFT)
        self.marker_ruler_side_var = tk.StringVar(
            value=self.opts.get("marker_ruler_side", "auto"))
        for text, val in (("自动", "auto"), ("泳道旁", "lane"),
                          ("图左", "left"), ("图右", "right")):
            ttk.Radiobutton(
                side_row, text=text, value=val,
                variable=self.marker_ruler_side_var,
                command=self._on_mw_display).pack(side=tk.LEFT, padx=2)

        dye_box = ttk.LabelFrame(self.annot_tab, text="指示剂前沿",
                                 padding=(8, 6))
        dye_box.pack(fill=tk.X, pady=(0, 8))
        self.dye_status_var = tk.StringVar(value="未标注")
        ttk.Label(dye_box, textvariable=self.dye_status_var,
                  style="Hint.TLabel", wraplength=280,
                  justify=tk.LEFT).pack(anchor="w")
        dye_btns = ttk.Frame(dye_box)
        dye_btns.pack(fill=tk.X, pady=(4, 0))
        ttk.Button(dye_btns, text="点击标注",
                   command=self._ui_start_dye).pack(
            side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        ttk.Button(dye_btns, text="删除",
                   command=self._ui_clear_dye).pack(
            side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        mm_row = ttk.Frame(dye_box)
        mm_row.pack(fill=tk.X, pady=(4, 0))
        ttk.Label(mm_row, text="距离 mm：").pack(side=tk.LEFT)
        self.dye_mm_var = tk.StringVar()
        ttk.Entry(mm_row, textvariable=self.dye_mm_var,
                  width=8).pack(side=tk.LEFT, padx=2)
        ttk.Button(mm_row, text="设置",
                   command=self._set_dye_from_mm).pack(side=tk.LEFT, padx=2)

        band_box = ttk.LabelFrame(self.annot_tab, text="条带列表",
                                  padding=(6, 6))
        band_box.pack(fill=tk.X, pady=(0, 8))
        cols = ("lane", "band", "dist", "kda", "name")
        self.band_tree = ttk.Treeview(
            band_box, columns=cols, show="headings", height=4,
            selectmode="browse")
        for c, text, width in zip(
                cols, ("泳道", "#", "距/mm", self.model.mw_unit, "名称"),
                (48, 32, 62, 52, 90)):
            self.band_tree.heading(c, text=text)
            self.band_tree.column(c, width=width, anchor="center",
                                  stretch=False)
        sb = ttk.Scrollbar(band_box, orient="vertical",
                           command=self.band_tree.yview)
        self.band_tree.configure(yscrollcommand=sb.set)
        self.band_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.band_tree.bind("<<TreeviewSelect>>",
                            self._on_band_tree_select)

        form = ttk.LabelFrame(self.annot_tab, text="名称", padding=(8, 6))
        form.pack(fill=tk.X)
        row = ttk.Frame(form)
        row.pack(fill=tk.X)
        ttk.Label(row, text="名称：").pack(side=tk.LEFT)
        self.name_var = tk.StringVar()
        ttk.Entry(row, textvariable=self.name_var).pack(
            side=tk.LEFT, fill=tk.X, expand=True, padx=4)
        self.name_mw_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(form, text="显示计算分子量",
                        variable=self.name_mw_var).pack(
            anchor="w", pady=(4, 0))
        side_row = ttk.Frame(form)
        side_row.pack(fill=tk.X, pady=(2, 0))
        ttk.Label(side_row, text="标注侧：").pack(side=tk.LEFT)
        self.name_side_var = tk.StringVar(value="auto")
        for text, val in (("左", "left"), ("右", "right"),
                          ("自动", "auto")):
            ttk.Radiobutton(side_row, text=text, value=val,
                            variable=self.name_side_var).pack(
                side=tk.LEFT, padx=4)
        color_row = ttk.Frame(form)
        color_row.pack(fill=tk.X, pady=(2, 0))
        ttk.Label(color_row, text="颜色：").pack(side=tk.LEFT)
        self.name_color_var = tk.StringVar(value=self.name_color)
        for text, val in (("黑", "#000000"), ("白", "#FFFFFF"),
                          ("红", "#C00000")):
            ttk.Radiobutton(
                color_row, text=text, value=val,
                variable=self.name_color_var,
                command=self._on_name_color).pack(side=tk.LEFT, padx=2)
        custom_row = ttk.Frame(form)
        custom_row.pack(fill=tk.X, pady=(2, 0))
        ttk.Label(custom_row, text="自定义：").pack(side=tk.LEFT)
        self.color_btn = tk.Button(
            custom_row, text="自定…", width=6,
            command=self._choose_label_color)
        self.color_btn.pack(side=tk.LEFT, padx=2)
        self.color_swatch = tk.Label(
            custom_row, text="  ", width=3, bg=self.name_color,
            relief="solid", bd=1)
        self.color_swatch.pack(side=tk.LEFT, padx=2)
        btns = ttk.Frame(form)
        btns.pack(fill=tk.X, pady=(6, 0))
        ttk.Button(btns, text="应用名称", width=8,
                   command=self._apply_name_from_form).pack(
            side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        ttk.Button(btns, text="删除名称", width=8,
                   command=self._on_delete_label_clicked).pack(
            side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        ttk.Button(btns, text="图上点选", width=8,
                   command=self.start_naming).pack(
            side=tk.LEFT, expand=True, fill=tk.X, padx=2)

        # 5) 定量分析
        self.quant_tab = ttk.Frame(self.notebook, padding=(10, 10))
        self.notebook.add(self.quant_tab, text="Marker / 定量")

        marker_box = ttk.LabelFrame(
            self.quant_tab, text="Marker 分子量（标准曲线用）",
            padding=(8, 6))
        marker_box.pack(fill=tk.X, pady=(0, 8))
        row_lane = ttk.Frame(marker_box)
        row_lane.pack(fill=tk.X)
        ttk.Label(row_lane, text="泳道：").pack(side=tk.LEFT)
        self.marker_lane_var = tk.StringVar()
        self.marker_lane_combo = ttk.Combobox(
            row_lane, textvariable=self.marker_lane_var,
            state="readonly", width=8)
        self.marker_lane_combo.pack(side=tk.LEFT, padx=4)
        self.marker_lane_combo.bind(
            "<<ComboboxSelected>>", self._on_marker_lane_selected)
        ttk.Button(row_lane, text="设为/取消 Marker",
                   command=self._toggle_marker_lane).pack(
            side=tk.LEFT, padx=2)
        unit_row = ttk.Frame(marker_box)
        unit_row.pack(fill=tk.X, pady=(4, 0))
        ttk.Label(unit_row, text="单位：").pack(side=tk.LEFT)
        self.mw_unit_var = tk.StringVar(value=self.model.mw_unit)
        for text in ("kDa", "bp"):
            ttk.Radiobutton(
                unit_row, text=text, value=text,
                variable=self.mw_unit_var,
                command=self._on_mw_unit).pack(side=tk.LEFT, padx=4)
        self.marker_mw_label = ttk.Label(
            marker_box,
            text="分子量（%s，从上到下，逗号分隔）：" % self.model.mw_unit)
        self.marker_mw_label.pack(anchor="w", pady=(4, 0))
        self.marker_kda_var = tk.StringVar()
        self.marker_kda_entry = ttk.Entry(
            marker_box, textvariable=self.marker_kda_var)
        self.marker_kda_entry.pack(fill=tk.X, pady=(2, 0))
        self.marker_kda_entry.bind("<Return>",
                                   self._on_marker_entry_return)
        self.marker_kda_entry.bind("<FocusOut>",
                                   self._on_marker_entry_focusout)
        ttk.Label(marker_box, text="输入后按 Enter 或点“应用分子量”。",
                  style="Hint.TLabel").pack(anchor="w")
        row_btns = ttk.Frame(marker_box)
        row_btns.pack(fill=tk.X, pady=(4, 0))
        ttk.Button(row_btns, text="应用分子量",
                   command=self._apply_marker_kda).pack(
            side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        ttk.Button(row_btns, text="清除",
                   command=self._clear_marker_kda).pack(
            side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        self.marker_status_var = tk.StringVar(value="还没有 Marker 分子量。")
        ttk.Label(marker_box, textvariable=self.marker_status_var,
                  style="Hint.TLabel", wraplength=280,
                  justify=tk.LEFT).pack(fill=tk.X, pady=(4, 0))

        self.quant_summary_var = tk.StringVar(value="Marker 不足，无法拟合。")
        ttk.Label(self.quant_tab, textvariable=self.quant_summary_var,
                  style="Hint.TLabel", wraplength=280,
                  justify=tk.LEFT).pack(fill=tk.X, pady=(0, 8))
        ttk.Button(self.quant_tab, text="打开标准曲线与定量表",
                   command=self._open_quant_window).pack(
            fill=tk.X, pady=3)
        ttk.Button(self.quant_tab, text="刷新定量结果",
                   command=self._refresh_quant_summary).pack(
            fill=tk.X, pady=3)
        ttk.Button(self.quant_tab, text="重新计算灰度",
                   command=self._refresh_quant_summary).pack(
            fill=tk.X, pady=3)
        ttk.Label(self.quant_tab,
                  text="标准曲线：Marker 距离–log10(分子量) 线性拟合；\n"
                       "定量表同时给出拟合/插值分子量与条带灰度。",
                  style="Hint.TLabel", wraplength=280,
                  justify=tk.LEFT).pack(fill=tk.X, pady=(8, 0))

        # 6) 输出
        self.output_tab = ttk.Frame(self.notebook, padding=(10, 10))
        self.notebook.add(self.output_tab, text="输出")
        ttk.Button(self.output_tab, text="保存 PNG / CSV",
                   command=self._on_save_clicked).pack(
            fill=tk.X, pady=3)
        ttk.Button(self.output_tab, text="导出进阶定量结果…",
                   command=self._export_advanced_dialog).pack(
            fill=tk.X, pady=3)
        ttk.Button(self.output_tab, text="适应窗口（r）",
                   command=self._fit_view_button).pack(
            fill=tk.X, pady=3)
        ttk.Button(self.output_tab, text="关闭窗口",
                   command=self._on_close_clicked).pack(
            fill=tk.X, pady=3)
        ttk.Label(self.output_tab,
                  text="保存后仍可切回“编辑 / 撤销”修改，再保存。",
                  style="Hint.TLabel", wraplength=240,
                  justify=tk.LEFT).pack(fill=tk.X, pady=(8, 0))

    def _grid_buttons(self, parent, items):
        parent.columnconfigure(0, weight=1)
        parent.columnconfigure(1, weight=1)
        for i, (text, cmd) in enumerate(items):
            ttk.Button(parent, text=text, command=cmd).grid(
                row=i // 2, column=i % 2, sticky="ew", padx=2, pady=2)

    def _on_layer_var(self, key, var):
        self.opts[key] = bool(var.get())
        if key == "marker_ruler" and hasattr(self, "marker_ruler_var"):
            self.marker_ruler_var.set(self.opts[key])
        if key == "all_band_mw" and hasattr(self, "all_band_mw_var"):
            self.all_band_mw_var.set(self.opts[key])
        self.redraw()

    def _set_opts(self, opts):
        self.opts.update(opts)
        for key, var in self.opts_vars.items():
            var.set(bool(self.opts[key]))
        if hasattr(self, "marker_ruler_var"):
            self.marker_ruler_var.set(
                bool(self.opts.get("marker_ruler", True)))
            self.all_band_mw_var.set(
                bool(self.opts.get("all_band_mw", True)))
        self.redraw()

    def _preset_measure(self):
        self._set_opts(default_display_options())

    def _preset_paper(self):
        self._set_opts(PAPER_OPTIONS)

    def _preset_minimal(self):
        self._set_opts(MINIMAL_OPTIONS)

    def _show_all_layers(self):
        self._set_opts({k: True for k, _, _ in DISPLAY_OPTIONS})

    def _hide_all_layers(self):
        self._set_opts({k: False for k, _, _ in DISPLAY_OPTIONS})

    def _fit_view_button(self):
        self.fit_view()
        self.redraw()

    # -- Marker 分子量 -----------------------------------------------------
    def _refresh_marker_ui(self):
        if not hasattr(self, "marker_lane_combo"):
            return
        labels = self.model.labels()
        self.marker_lane_combo["values"] = labels
        if not labels:
            self.marker_lane_var.set("")
            self.marker_kda_var.set("")
            self.marker_status_var.set("还没有泳道。")
            return
        cur = self.marker_lane_var.get()
        if cur not in labels:
            idx = next((i for i, l in enumerate(self.model.lanes)
                        if l["marker"]), 0)
            self.marker_lane_var.set(labels[idx])
        self._on_marker_lane_selected()
        parts = []
        for i, l in enumerate(self.model.lanes):
            if l["marker"]:
                vals = self.model.marker_kda.get(i)
                parts.append("%s: %s" % (
                    labels[i],
                    ", ".join("%g" % v for v in vals) if vals else "未填"))
        self.marker_status_var.set(
            "；".join(parts) if parts else "还没有 Marker 泳道。")
        self._refresh_lane_name_ui()

    def _on_mw_unit(self):
        unit = self.mw_unit_var.get()
        if unit not in ("kDa", "bp"):
            unit = "kDa"
        self.model.mw_unit = unit
        try:
            self.marker_mw_label.configure(
                text="分子量（%s，从上到下，逗号分隔）：" % unit)
            self.band_tree.heading("kda", text=unit)
        except Exception:
            pass
        self._refresh_band_tree()
        self._refresh_quant_summary()
        self._update_hud()
        self.redraw()

    def _on_marker_lane_selected(self, event=None):
        labels = self.model.labels()
        label = self.marker_lane_var.get()
        if label not in labels:
            return
        idx = labels.index(label)
        vals = self.model.marker_kda.get(idx)
        self.marker_kda_var.set(
            ", ".join("%g" % v for v in vals) if vals else "")

    def _marker_lane_index(self):
        labels = self.model.labels()
        label = self.marker_lane_var.get()
        if label not in labels:
            self._msg("先选择一个泳道。")
            return None
        return labels.index(label)

    def _toggle_marker_lane(self):
        idx = self._marker_lane_index()
        if idx is None:
            self._update_hud()
            return
        lane = self.model.lanes[idx]
        lane["marker"] = not lane["marker"]
        if not lane["marker"]:
            self.model.marker_kda.pop(idx, None)
        self._msg("泳道 %s 已%s Marker。%s" % (
            self.model.labels()[idx],
            "设为" if lane["marker"] else "取消",
            "请在上面输入分子量。" if lane["marker"] else ""))
        self._refresh_band_tree()
        self._refresh_marker_ui()
        self._refresh_quant_summary()
        self._update_hud()
        self.redraw()

    def _apply_marker_kda(self):
        idx = self._marker_lane_index()
        if idx is None:
            self._update_hud()
            return
        bs = self.model.bands.get(idx, [])
        if not bs:
            self._msg("这条泳道还没有条带；先测条带再填分子量。")
            self._update_hud()
            return
        try:
            vals = parse_kda(self.marker_kda_var.get())
        except ValueError:
            self._msg("格式不对：请输入逗号分隔的数字，例如 120,70,55。")
            self._update_hud()
            return
        if not vals:
            self._msg("请输入至少一个分子量。")
            self._update_hud()
            return
        if len(vals) != len(bs):
            self._msg("输入了 %d 个值，但泳道 %s 有 %d 条带；"
                      "请按从上到下的条带数输入。"
                      % (len(vals), self.model.labels()[idx], len(bs)))
            self._update_hud()
            return
        self.model.lanes[idx]["marker"] = True
        if not self.model.set_marker_kda(idx, vals):
            self._msg("分子量必须为正数，且数量要与条带数一致。")
            self._update_hud()
            return
        self._msg("已为泳道 %s 设置 %d 个分子量：%s %s。"
                  % (self.model.labels()[idx], len(vals),
                     ", ".join("%g" % v for v in vals),
                     self.model.mw_unit))
        self._refresh_band_tree()
        self._refresh_marker_ui()
        self._refresh_quant_summary()
        self._update_hud()
        self.redraw()
        try:
            self.canvas.draw()
        except Exception:
            pass

    def _on_marker_entry_return(self, event=None):
        self._apply_marker_kda()
        return "break"

    def _on_marker_entry_focusout(self, event=None):
        if self.marker_kda_var.get().strip():
            self._apply_marker_kda()

    def _clear_marker_kda(self):
        idx = self._marker_lane_index()
        if idx is None:
            self._update_hud()
            return
        self.model.marker_kda.pop(idx, None)
        self.marker_kda_var.set("")
        self._msg("已清除泳道 %s 的分子量。" % self.model.labels()[idx])
        self._refresh_band_tree()
        self._refresh_marker_ui()
        self._refresh_quant_summary()
        self._update_hud()
        self.redraw()

    # -- 泳道名称 ---------------------------------------------------------
    def _lane_name_values(self):
        labels = self.model.labels()
        return ["%d (%s)" % (i + 1, labels[i]) for i in range(len(labels))]

    def _lane_name_index(self):
        raw = self.lane_name_var.get().strip()
        try:
            return int(raw.split()[0]) - 1
        except (ValueError, IndexError):
            return None

    def _refresh_lane_name_ui(self):
        if not hasattr(self, "lane_name_combo"):
            return
        n = len(self.model.lanes)
        values = self._lane_name_values()
        self.lane_name_combo["values"] = values
        idx = self._lane_name_index()
        if idx is None or not (0 <= idx < n):
            idx = 0
        self.lane_name_var.set(values[idx] if values else "")
        self._on_lane_name_selected()

    def _on_lane_name_selected(self, event=None):
        idx = self._lane_name_index()
        if idx is not None and 0 <= idx < len(self.model.lanes):
            self.lane_name_entry_var.set(self.model.labels()[idx])

    def _apply_lane_name(self):
        idx = self._lane_name_index()
        if idx is None:
            self._msg("先选择一个泳道。")
            self._update_hud()
            return
        if not (0 <= idx < len(self.model.lanes)):
            self._msg("泳道序号超出范围。")
            self._update_hud()
            return
        text = self.lane_name_entry_var.get().strip()
        auto = self.model.auto_labels()[idx]
        if not text or text == auto:
            self.model.lane_labels.pop(idx, None)
            self._msg("泳道 %s 已恢复自动编号。" % auto)
        else:
            self.model.lane_labels[idx] = text
            self._msg("泳道 %d 已命名为“%s”。" % (idx + 1, text))
        self._refresh_lane_name_ui()
        self._refresh_band_tree()
        self._refresh_marker_ui()
        self._update_hud()
        self.redraw()

    def _reset_lane_name(self):
        idx = self._lane_name_index()
        if idx is not None and 0 <= idx < len(self.model.lanes):
            self.model.lane_labels.pop(idx, None)
            self._msg("泳道 %s 已恢复自动编号。"
                      % self.model.auto_labels()[idx])
        self._refresh_lane_name_ui()
        self._refresh_band_tree()
        self._refresh_marker_ui()
        self._update_hud()
        self.redraw()

    def _on_lane_color(self):
        self.lane_color = self.lane_color_var.get() or "#000000"
        self.opts["lane_color"] = self.lane_color
        self.redraw()

    def _on_mw_display(self):
        self.opts["marker_ruler"] = bool(self.marker_ruler_var.get())
        self.opts["all_band_mw"] = bool(self.all_band_mw_var.get())
        self.opts["marker_ruler_side"] = self.marker_ruler_side_var.get()
        for key, var in getattr(self, "opts_vars", {}).items():
            if key in ("marker_ruler", "all_band_mw"):
                var.set(bool(self.opts[key]))
        self.redraw()

    def _on_font_size(self):
        try:
            lane_fs = float(self.lane_font_var.get())
            band_fs = float(self.band_font_var.get())
        except ValueError:
            self._msg("字号请输入数字（5–24）。")
            self._update_hud()
            return
        lane_fs = min(24.0, max(5.0, lane_fs))
        band_fs = min(24.0, max(5.0, band_fs))
        self.opts["lane_font_size"] = lane_fs
        self.opts["band_font_size"] = band_fs
        self.lane_font_var.set("%g" % lane_fs)
        self.band_font_var.set("%g" % band_fs)
        self.redraw()
        try:
            self.canvas.draw()
        except Exception:
            pass

    # -- 条带列表 / 名称表单 ---------------------------------------------
    def _refresh_band_tree(self):
        if not hasattr(self, "band_tree"):
            return
        tree = self.band_tree
        tree.delete(*tree.get_children())
        for lane, bs in enumerate(self.model.lanes):
            for k, b in enumerate(sorted(self.model.bands.get(lane, []),
                                         key=lambda x: x["center"])):
                kda, _ = self.model.estimate_kda(b["dist_val"])
                lab = self.model.band_labels.get(b["uid"], {})
                tree.insert("", "end", iid=str(b["uid"]),
                            values=(self.model.labels()[lane], k + 1,
                                    "%.1f" % b["dist_val"],
                                    format_kda(kda),
                                    lab.get("text", "")))
        if self.selected_uid and tree.exists(str(self.selected_uid)):
            tree.selection_set(str(self.selected_uid))
            tree.see(str(self.selected_uid))

    def _on_band_tree_select(self, event=None):
        sel = self.band_tree.selection()
        if not sel:
            return
        try:
            uid = int(sel[0])
        except ValueError:
            return
        lane, band = self.model.band_by_uid(uid)
        if band is None:
            return
        self.selected_uid = uid
        self._load_band_into_form(lane, band)
        self.redraw()

    def _load_band_into_form(self, lane, band):
        lab = self.model.band_labels.get(band["uid"], {})
        self.name_var.set(lab.get("text", ""))
        self.name_mw_var.set(bool(lab.get("show_mw", True)))
        side = lab.get("side", "auto")
        if side not in ("left", "right", "auto"):
            side = "auto"
        self.name_side_var.set(side)
        self._set_color_swatch(lab.get("color", "#000000"))
        bs = sorted(self.model.bands.get(lane, []),
                    key=lambda x: x["center"])
        idx = next((j for j, x in enumerate(bs)
                    if x["uid"] == band["uid"]), 0) + 1
        self._msg("已选中泳道 %s 的第 %d 条带；输入名称后点“应用名称”。"
                  % (self.model.labels()[lane], idx))

    def _set_color_swatch(self, color):
        self.name_color = color or "#000000"
        try:
            self.name_color_var.set(self.name_color)
            self.color_swatch.configure(bg=self.name_color)
        except Exception:
            pass

    def _on_name_color(self):
        self.name_color = self.name_color_var.get() or "#000000"
        try:
            self.color_swatch.configure(bg=self.name_color)
        except Exception:
            pass

    def _choose_label_color(self):
        try:
            from tkinter import colorchooser
        except Exception:
            self._msg("当前环境不支持颜色选择。")
            return
        _rgb, hexv = colorchooser.askcolor(
            color=self.name_color, parent=self.root,
            title="选择条带名称颜色")
        if hexv:
            self._set_color_swatch(hexv)

    def _apply_name_from_form(self):
        uid = self.selected_uid
        if uid is None:
            self._msg("先在条带列表或图上选中一条带。")
            self._update_hud()
            return
        lane, band = self.model.band_by_uid(uid)
        if band is None:
            self._msg("所选条带已不存在，请刷新列表。")
            self._update_hud()
            return
        text = self.name_var.get().strip()
        if not text:
            if uid in self.model.band_labels:
                del self.model.band_labels[uid]
                self._msg("名称为空，已删除该条带的名称。")
            else:
                self._msg("请输入名称。")
            self._refresh_band_tree()
            self._refresh_marker_ui()
            self._update_hud()
            self.redraw()
            return
        side = self.name_side_var.get()
        if side == "auto":
            side = ("left" if self.model.lanes[lane]["x"] < self.W / 2
                    else "right")
        kda, _ = self.model.estimate_kda(band["dist_val"])
        self.model.band_labels[uid] = {
            "text": text,
            "side": side,
            "show_mw": bool(self.name_mw_var.get() and kda is not None),
            "color": self.name_color or "#000000",
        }
        self._msg("已标注“%s”（%s侧）。" %
                  (text, "左" if side == "left" else "右"))
        self._refresh_band_tree()
        self._refresh_marker_ui()
        self._update_hud()
        self.redraw()

    # -- 指示剂前沿 -------------------------------------------------------
    def _update_dye_status(self):
        if not hasattr(self, "dye_status_var"):
            return
        if self.model.dye_front is None:
            self.dye_status_var.set("未标注")
        else:
            d = (self.model.dye_front - self.model.ref_y) * self.model.scale
            self.dye_status_var.set(
                "y=%.1f px，距加样线 %.2f %s"
                % (self.model.dye_front, d, self.model.unit))

    def _ui_clear_dye(self):
        if self.model.dye_front is None:
            self._msg("还没有标注指示剂前沿。")
        else:
            self.model.dye_front = None
            self._msg("已删除指示剂前沿。")
        self._update_dye_status()
        self._update_hud()
        self.redraw()

    def _set_dye_from_mm(self):
        try:
            mm = float(self.dye_mm_var.get().strip())
        except ValueError:
            self._msg("请输入数字（mm）。")
            self._update_hud()
            return
        y = self.model.ref_y + mm / self.model.scale
        self.model.dye_front = float(np.clip(y, 0, self.H - 1))
        self._msg("已按 %.2f %s 设置指示剂前沿。" % (mm, self.model.unit))
        self._update_dye_status()
        self._update_hud()
        self.redraw()

    # -- 定量分析 ---------------------------------------------------------
    def _quant_rows(self):
        fit = self.model.fit_standard_curve()
        gray = compute_gray_stats(self.rgb, self.model)
        rows = []
        for lane, bs in enumerate(self.model.lanes):
            for k, b in enumerate(sorted(self.model.bands.get(lane, []),
                                         key=lambda x: x["center"])):
                fit_kda, extrap = self.model.estimate_kda_fit(b["dist_val"])
                piece_kda, _ = self.model.estimate_kda(b["dist_val"])
                g = gray.get(b["uid"], {})
                rows.append({
                    "lane": self.model.labels()[lane],
                    "band": k + 1,
                    "dist": b["dist_val"],
                    "fit": fit_kda,
                    "fit_extrap": extrap,
                    "piece": piece_kda,
                    "gray": g,
                    "name": self.model.band_labels.get(
                        b["uid"], {}).get("text", ""),
                })
        return rows, fit

    def _refresh_quant_summary(self):
        rows, fit = self._quant_rows()
        if fit is None:
            self.quant_summary_var.set(
                "Marker 不足（至少 2 条），无法拟合标准曲线。")
        else:
            self.quant_summary_var.set(
                "Marker %d 点\nlog10(%s) = %.4f %+.4f·d\nR² = %.4f\n"
                "条带数：%d（灰度已计算）"
                % (fit["n"], self.model.mw_unit, fit["intercept"],
                   fit["slope"], fit["r2"], len(rows)))
        if getattr(self, "quant_window", None) is not None:
            self._refresh_quant_window()

    def _open_quant_window(self):
        if getattr(self, "quant_window", None) is not None:
            try:
                self.quant_window.lift()
                return
            except Exception:
                self.quant_window = None
        win = tk.Toplevel(self.root)
        win.title("标准曲线与条带定量")
        win.geometry("1200x780")
        win.transient(self.root)
        self.quant_window = win
        win.protocol("WM_DELETE_WINDOW", self._close_quant_window)

        top = ttk.Frame(win, padding=(10, 10))
        top.pack(side=tk.TOP, fill=tk.X)
        plot_frame = ttk.Frame(top)
        plot_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.quant_fig = Figure(figsize=(5.2, 3.3), dpi=100)
        self.quant_ax = self.quant_fig.add_subplot(111)
        self.quant_canvas = FigureCanvasTkAgg(self.quant_fig,
                                              master=plot_frame)
        self.quant_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        side = ttk.Frame(top, padding=(12, 0, 0, 0))
        side.pack(side=tk.RIGHT, fill=tk.Y)
        self.quant_text_var = tk.StringVar()
        ttk.Label(side, textvariable=self.quant_text_var,
                  style="Hint.TLabel", wraplength=380,
                  justify=tk.LEFT).pack(anchor="w")
        ttk.Button(side, text="刷新",
                   command=self._refresh_quant_window).pack(
            fill=tk.X, pady=(10, 3))
        ttk.Button(side, text="导出定量 CSV",
                   command=self._export_quant_csv).pack(
            fill=tk.X, pady=3)
        ttk.Button(side, text="关闭",
                   command=self._close_quant_window).pack(
            fill=tk.X, pady=3)

        table_frame = ttk.Frame(win, padding=(10, 0, 10, 10))
        table_frame.pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True)
        cols = ("lane", "band", "dist", "fit", "piece", "mean", "min",
                "max", "bg", "signal", "area")
        self.quant_tree = ttk.Treeview(
            table_frame, columns=cols, show="headings", height=12)
        heads = ("泳道", "带#", "距/mm", "拟合 %s" % self.model.mw_unit,
                 "插值 %s" % self.model.mw_unit,
                 "平均灰度", "最小", "最大", "背景", "净信号", "面积")
        widths = (55, 45, 70, 80, 80, 80, 60, 60, 60, 70, 70)
        for c, text, width in zip(cols, heads, widths):
            self.quant_tree.heading(c, text=text)
            self.quant_tree.column(c, width=width, anchor="center",
                                   stretch=False)
        vs = ttk.Scrollbar(table_frame, orient="vertical",
                           command=self.quant_tree.yview)
        hs = ttk.Scrollbar(table_frame, orient="horizontal",
                           command=self.quant_tree.xview)
        self.quant_tree.configure(yscrollcommand=vs.set,
                                  xscrollcommand=hs.set)
        self.quant_tree.grid(row=0, column=0, sticky="nsew")
        vs.grid(row=0, column=1, sticky="ns")
        hs.grid(row=1, column=0, sticky="ew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        self._refresh_quant_window()

    def _close_quant_window(self):
        try:
            self.quant_window.destroy()
        except Exception:
            pass
        self.quant_window = None
        self.quant_canvas = None
        self.quant_tree = None
        self.help_window = None
        # 进阶灰度分析
        self.adv_window = None
        self.adv_tree = None
        self.adv_rows = []
        self.adv_meta = {}
        self.adv_profiles = {}
        self.adv_lanes = []
        self.adv_model_var = tk.StringVar(value="Gaussian")
        self.adv_bg_var = tk.StringVar(value="局部线性")
        self.adv_target_var = tk.StringVar(value="每泳道最上方条带")
        self.adv_summary_var = tk.StringVar(value="尚未运行进阶分析。")

    def _refresh_quant_window(self):
        if getattr(self, "quant_window", None) is None:
            return
        rows, fit = self._quant_rows()
        ax = self.quant_ax
        ax.clear()
        if fit is not None:
            xs = [p[0] for p in fit["points"]]
            ys = [np.log10(p[1]) for p in fit["points"]]
            ax.scatter(xs, ys, color="#C62828", label="Marker", zorder=3)
            xx = np.linspace(min(xs), max(xs), 100)
            ax.plot(xx, fit["slope"] * xx + fit["intercept"],
                    color="#1565C0", lw=1.5, label="fit")
            ax.set_xlabel("distance / mm")
            ax.set_ylabel("log10(MW / %s)" % self.model.mw_unit)
            ax.set_title("R² = %.4f" % fit["r2"])
            ax.legend()
            ax.grid(alpha=0.3)
            self.quant_text_var.set(
                "Marker %d 点\nlog10(%s) = %.4f %+.4f·d\nR² = %.4f"
                % (fit["n"], self.model.mw_unit, fit["intercept"],
                   fit["slope"], fit["r2"]))
        else:
            ax.text(0.5, 0.5, "Marker 不足（至少 2 条）",
                    ha="center", va="center", transform=ax.transAxes)
            ax.set_axis_off()
            self.quant_text_var.set("Marker 不足，无法拟合。")
        try:
            self.quant_fig.tight_layout()
        except Exception:
            pass
        self.quant_canvas.draw_idle()
        tree = self.quant_tree
        try:
            tree.heading("fit", text="拟合 %s" % self.model.mw_unit)
            tree.heading("piece", text="插值 %s" % self.model.mw_unit)
        except Exception:
            pass
        tree.delete(*tree.get_children())
        for r in rows:
            g = r["gray"]
            fit_txt = format_kda(r["fit"]) if r["fit"] is not None else ""
            if r["fit_extrap"] and fit_txt:
                fit_txt += "~"
            tree.insert("", "end", values=(
                r["lane"], r["band"], "%.1f" % r["dist"],
                fit_txt, format_kda(r["piece"]),
                ("%.1f" % g["mean"]) if g else "",
                ("%.0f" % g["min"]) if g else "",
                ("%.0f" % g["max"]) if g else "",
                ("%.1f" % g["bg"]) if g else "",
                ("%.1f" % g["signal"]) if g else "",
                str(g["area"]) if g else "",
            ))

    def _export_quant_csv(self):
        rows, fit = self._quant_rows()
        path = os.path.join(BASE, self.out_prefix + "_quantification.csv")
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.writer(f)
                w.writerow(["lane", "band_index", "distance_value",
                            "fit_kda", "fit_extrapolated", "piecewise_kda",
                            "gray_mean", "gray_min", "gray_max",
                            "gray_bg", "gray_signal", "gray_area",
                            "band_name", "unit", "mw_unit"])
                for r in rows:
                    g = r["gray"]
                    w.writerow([
                        r["lane"], r["band"], "%.3f" % r["dist"],
                        "" if r["fit"] is None else "%.2f" % r["fit"],
                        "1" if r["fit_extrap"] else "0",
                        "" if r["piece"] is None else "%.2f" % r["piece"],
                        ("%.2f" % g["mean"]) if g else "",
                        ("%.2f" % g["min"]) if g else "",
                        ("%.2f" % g["max"]) if g else "",
                        ("%.2f" % g["bg"]) if g else "",
                        ("%.2f" % g["signal"]) if g else "",
                        str(g["area"]) if g else "",
                        r["name"], self.model.unit, self.model.mw_unit,
                    ])
            self._msg("已导出定量表：%s" % path)
        except Exception as e:
            self._msg("导出失败：%s" % e)

    # -- 进阶灰度分析（GelPy 引擎） ---------------------------------------
    def _ensure_adv_vars(self):
        if not hasattr(self, "adv_model_var"):
            self.adv_model_var = tk.StringVar(value="Gaussian")
            self.adv_bg_var = tk.StringVar(value="局部线性")
            self.adv_target_var = tk.StringVar(value="每泳道最上方条带")
            self.adv_summary_var = tk.StringVar(value="尚未运行进阶分析。")
            self.adv_trim_var = tk.StringVar(value="100%")
            self.adv_smooth_var = tk.StringVar(value="5")
            self.adv_margin_var = tk.StringVar(value="8")
            self.adv_pad_var = tk.StringVar(value="6")
            self.adv_sat_var = tk.StringVar(value="20")
            self.adv_polarity_var = tk.StringVar(value="暗带（亮背景）")
            self.adv_denom_var = tk.StringVar(value="全部条带")
            self.adv_merge_var = tk.StringVar(value="关闭")
            self.adv_fixed_var = tk.BooleanVar(value=False)
            self.adv_fixed_top_var = tk.StringVar(value="115")
            self.adv_fixed_bottom_var = tk.StringVar(value="150")

    def _advanced_lanes(self):
        labels = self.model.labels()
        out = []
        for i, l in enumerate(self.model.lanes):
            left, right = self.model.bounds(i)
            bands = [dict(top=b["top"], bottom=b["bottom"], uid=b["uid"])
                     for b in sorted(self.model.bands.get(i, []),
                                     key=lambda x: x["center"])]
            out.append(dict(label=labels[i], left=left, right=right,
                            marker=bool(l["marker"]), bands=bands, index=i))
        return out

    def _run_advanced(self):
        self._ensure_adv_vars()
        if suepa_quant is None:
            self._msg("未找到 suepa_quant.py，无法使用进阶分析。")
            return
        lanes = self._advanced_lanes()
        if not any((not l["marker"]) and l["bands"] for l in lanes):
            self.adv_summary_var.set(
                "还没有可分析的条带：先完成泳道和条带标注。")
            return
        target_uid = None
        if self.adv_target_var.get().startswith("当前"):
            target_uid = self.selected_uid
            if target_uid is None:
                self._msg("当前没有选中条带，已改用每泳道最上方条带。")
        try:
            fixed = None
            if self.adv_fixed_var.get():
                ft = float(self.adv_fixed_top_var.get())
                fb = float(self.adv_fixed_bottom_var.get())
                if fb <= ft:
                    raise ValueError
                fixed = (ft, fb)
            trim = {"100%": 0.0, "90%": 0.05, "80%": 0.10,
                    "60%": 0.20}.get(self.adv_trim_var.get(), 0.0)
            smooth = {"无": 1, "3": 3, "5": 5,
                      "7": 7}.get(self.adv_smooth_var.get(), 5)
            margin = int(self.adv_margin_var.get())
            pad = int(self.adv_pad_var.get())
            sat = float(self.adv_sat_var.get())
            pol = ("light" if "亮带" in self.adv_polarity_var.get()
                   else "dark")
            denom = {"全部条带": "all",
                     "目标带 + 下方条带": "target_lower",
                     "整条泳道 profile": "profile"}.get(
                         self.adv_denom_var.get(), "all")
            merge = (0.0 if self.adv_merge_var.get() == "关闭"
                     else float(self.adv_merge_var.get()))
        except Exception:
            self._msg("高级选项里有无效数值（固定 T 窗口或合并距离）。")
            return
        try:
            self.root.config(cursor="watch")
            self.root.update_idletasks()
            rows, meta, profiles = suepa_quant.analyze(
                self.rgb, lanes,
                model_name=self.adv_model_var.get(),
                bg_name=self.adv_bg_var.get(),
                target_uid=target_uid, smooth=smooth,
                roi_trim=trim, bg_margin=margin, fit_pad=pad,
                sat_threshold=sat, polarity=pol,
                ri_denominator=denom, merge_gap=merge,
                fixed_window=fixed)
        except Exception as e:
            self._msg("进阶分析失败：%s" % e)
            return
        finally:
            try:
                self.root.config(cursor="")
            except Exception:
                pass
        self.adv_rows = rows
        self.adv_meta = meta
        self.adv_profiles = profiles
        self.adv_lanes = lanes
        self._refresh_advanced_table()

    def _open_help_window(self):
        if getattr(self, "help_window", None) is not None:
            try:
                self.help_window.lift()
                return
            except Exception:
                self.help_window = None
        win = tk.Toplevel(self.root)
        win.title("SUEPA 帮助")
        win.geometry("1000x720")
        win.transient(self.root)
        self.help_window = win
        win.protocol("WM_DELETE_WINDOW", self._close_help_window)

        body = ttk.Frame(win, padding=(10, 10))
        body.pack(fill=tk.BOTH, expand=True)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)
        left = ttk.Frame(body)
        left.grid(row=0, column=0, sticky="ns")
        lb = tk.Listbox(left, width=12, activestyle="none",
                        exportselection=False)
        lb.pack(side=tk.LEFT, fill=tk.Y)
        sb = ttk.Scrollbar(left, orient="vertical", command=lb.yview)
        sb.pack(side=tk.LEFT, fill=tk.Y)
        lb.configure(yscrollcommand=sb.set)

        right = ttk.Frame(body)
        right.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        right.columnconfigure(0, weight=1)
        right.rowconfigure(0, weight=1)
        txt = tk.Text(right, wrap="char", width=20, height=30,
                      padx=14, pady=12, relief="flat",
                      font=("Microsoft YaHei", 10),
                      spacing1=2, spacing3=4)
        ts = ttk.Scrollbar(right, orient="vertical", command=txt.yview)
        ts.grid(row=0, column=1, sticky="ns")
        txt.configure(yscrollcommand=ts.set)
        txt.grid(row=0, column=0, sticky="nsew")
        txt.tag_configure("title", font=("Microsoft YaHei", 13, "bold"),
                          spacing3=8)
        txt.tag_configure("body", font=("Microsoft YaHei", 10), spacing3=4)

        for title, _ in HELP_SECTIONS:
            lb.insert("end", title)

        def show(evt=None):
            sel = lb.curselection()
            if not sel:
                return
            title, content = HELP_SECTIONS[sel[0]]
            txt.configure(state="normal")
            txt.delete("1.0", "end")
            txt.insert("end", title + "\n", "title")
            txt.insert("end", content, "body")
            txt.configure(state="disabled")
            txt.see("1.0")

        self.help_list = lb
        self.help_text = txt
        lb.bind("<<ListboxSelect>>", show)
        lb.selection_set(0)
        show()

        bar = ttk.Frame(win, padding=(10, 0, 10, 10))
        bar.pack(fill=tk.X)
        ttk.Button(bar, text="关闭",
                   command=self._close_help_window).pack(side=tk.RIGHT)

    def _close_help_window(self):
        try:
            self.help_window.destroy()
        except Exception:
            pass
        self.help_window = None

    def _open_advanced_window(self):
        self._ensure_adv_vars()
        if suepa_quant is None:
            self._msg("未找到 suepa_quant.py，无法使用进阶分析。")
            return
        if getattr(self, "adv_window", None) is not None:
            try:
                self.adv_window.lift()
                self._refresh_advanced_table()
                return
            except Exception:
                self.adv_window = None
        win = tk.Toplevel(self.root)
        win.title("进阶灰度分析（GelPy 引擎）")
        win.geometry("1300x780")
        win.transient(self.root)
        self.adv_window = win
        win.protocol("WM_DELETE_WINDOW", self._close_advanced_window)

        box = ttk.LabelFrame(win, text="分析设置", padding=(10, 8))
        box.pack(fill=tk.X, padx=10, pady=(10, 4))
        row = ttk.Frame(box)
        row.pack(fill=tk.X)
        ttk.Label(row, text="拟合模型：").pack(side=tk.LEFT)
        ttk.Combobox(row, textvariable=self.adv_model_var,
                     values=suepa_quant.MODELS, state="readonly",
                     width=18).pack(side=tk.LEFT, padx=(0, 12))
        ttk.Label(row, text="背景：").pack(side=tk.LEFT)
        ttk.Combobox(row, textvariable=self.adv_bg_var,
                     values=suepa_quant.BACKGROUNDS, state="readonly",
                     width=13).pack(side=tk.LEFT, padx=(0, 12))
        ttk.Label(row, text="RI 目标：").pack(side=tk.LEFT)
        ttk.Combobox(row, textvariable=self.adv_target_var,
                     values=("每泳道最上方条带", "当前选中条带"),
                     state="readonly", width=16).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(row, text="运行分析",
                   command=self._run_advanced).pack(side=tk.LEFT)
        ttk.Label(box,
                  text="积分 = 框内局部背景校正；拟合 = Gaussian / EMG / 平顶；"
                       "RI = 目标带 / 分母。R² < 0.8 时自动回退积分。",
                  style="Hint.TLabel", wraplength=1240,
                  justify=tk.LEFT).pack(fill=tk.X, pady=(4, 0))

        adv = ttk.LabelFrame(win, text="高级选项（影响结果，按需调整）",
                             padding=(10, 6))
        adv.pack(fill=tk.X, padx=10, pady=(2, 4))
        specs = [
            ("泳道宽度", self.adv_trim_var, ("100%", "90%", "80%", "60%")),
            ("平滑", self.adv_smooth_var, ("无", "3", "5", "7")),
            ("背景锚点", self.adv_margin_var, ("3", "5", "8", "12")),
            ("拟合窗口", self.adv_pad_var, ("0", "3", "6", "10")),
            ("饱和阈值", self.adv_sat_var, ("10", "20", "30")),
            ("极性", self.adv_polarity_var,
             ("暗带（亮背景）", "亮带（暗背景）")),
            ("RI 分母", self.adv_denom_var,
             ("全部条带", "目标带 + 下方条带", "整条泳道 profile")),
            ("合并相邻带", self.adv_merge_var, ("关闭", "2", "5", "10")),
        ]
        for i, (lab, var, vals) in enumerate(specs):
            rr, cc = divmod(i, 3)
            ttk.Label(adv, text=lab).grid(
                row=rr, column=cc * 2, sticky="e", padx=(4, 2), pady=2)
            ttk.Combobox(adv, textvariable=var, values=vals,
                         state="readonly", width=11).grid(
                row=rr, column=cc * 2 + 1, sticky="w",
                padx=(0, 10), pady=2)
        frow = ttk.Frame(adv)
        frow.grid(row=3, column=0, columnspan=6, sticky="w", pady=(4, 0))
        ttk.Checkbutton(frow, text="固定 T 窗口（仅目标带）",
                        variable=self.adv_fixed_var).pack(side=tk.LEFT)
        ttk.Label(frow, text="上").pack(side=tk.LEFT, padx=(8, 2))
        ttk.Entry(frow, textvariable=self.adv_fixed_top_var,
                  width=5).pack(side=tk.LEFT)
        ttk.Label(frow, text="下").pack(side=tk.LEFT, padx=(8, 2))
        ttk.Entry(frow, textvariable=self.adv_fixed_bottom_var,
                  width=5).pack(side=tk.LEFT)
        ttk.Label(frow, text="px；勾选后所有泳道目标带用同一 y 窗口",
                  style="Hint.TLabel").pack(side=tk.LEFT, padx=6)

        ttk.Label(win, textvariable=self.adv_summary_var,
                  style="Hint.TLabel", wraplength=1260,
                  justify=tk.LEFT).pack(fill=tk.X, padx=10, pady=(0, 4))

        table = ttk.Frame(win, padding=(10, 0, 10, 4))
        table.pack(fill=tk.BOTH, expand=True)
        cols = ("lane", "target", "band", "top", "bottom", "width",
                "height", "area", "fit", "RI", "RIfit", "r2", "model",
                "min", "sat")
        heads = ("泳道", "目标", "带#", "上", "下", "宽", "峰高",
                 "积分面积", "拟合面积", "RI", "RI(拟合)", "R²",
                 "拟合模型", "极值灰度", "饱和")
        widths = (60, 42, 42, 52, 52, 48, 58, 82, 82, 58, 68, 55,
                  120, 72, 45)
        self.adv_tree = ttk.Treeview(table, columns=cols, show="headings",
                                     height=13)
        for c, text, width in zip(cols, heads, widths):
            self.adv_tree.heading(c, text=text)
            self.adv_tree.column(c, width=width, anchor="center",
                                 stretch=False)
        vs = ttk.Scrollbar(table, orient="vertical",
                           command=self.adv_tree.yview)
        hs = ttk.Scrollbar(table, orient="horizontal",
                           command=self.adv_tree.xview)
        self.adv_tree.configure(yscrollcommand=vs.set,
                                xscrollcommand=hs.set)
        self.adv_tree.grid(row=0, column=0, sticky="nsew")
        vs.grid(row=0, column=1, sticky="ns")
        hs.grid(row=1, column=0, sticky="ew")
        table.rowconfigure(0, weight=1)
        table.columnconfigure(0, weight=1)

        bar = ttk.Frame(win, padding=(10, 4, 10, 10))
        bar.pack(fill=tk.X)
        ttk.Button(bar, text="导出所选格式…",
                   command=self._export_advanced_dialog).pack(
            side=tk.LEFT, padx=(0, 6))
        ttk.Button(bar, text="预览 lane profile",
                   command=self._preview_advanced_profiles).pack(
            side=tk.LEFT, padx=(0, 6))
        ttk.Button(bar, text="关闭",
                   command=self._close_advanced_window).pack(side=tk.RIGHT)

        if not self.adv_rows:
            self._run_advanced()
        else:
            self._refresh_advanced_table()

    def _close_advanced_window(self):
        try:
            self.adv_window.destroy()
        except Exception:
            pass
        self.adv_window = None
        self.adv_tree = None

    def _refresh_advanced_table(self):
        self._ensure_adv_vars()
        tree = getattr(self, "adv_tree", None)
        if tree is None:
            return
        tree.delete(*tree.get_children())
        rows = self.adv_rows
        for r in rows:
            r2 = r.get("fit_r2")
            r2s = ("—" if r2 is None or
                   (isinstance(r2, float) and np.isnan(r2)) else "%.3f" % r2)
            tree.insert("", "end", values=(
                r["lane"], "T" if r["is_target"] else "", r["band"],
                "%.1f" % r["top"],
                "%.1f" % r["bottom"], "%.1f" % r["width"],
                "%.1f" % r["peak_height"], "%.1f" % r["area"],
                "%.1f" % r["fit_area"], "%.3f" % r["RI"],
                "%.3f" % r["RI_fit"], r2s, r["fit_model"],
                "%.0f" % r["min_gray"], "是" if r["saturated"] else "",
            ))
        if rows:
            fb = sum(1 for r in rows
                     if not r.get("fit_ok") and "integral" not in
                     str(r.get("fit_model")))
            denom_txt = {"all": "全部条带",
                         "target_lower": "目标带+下方",
                         "profile": "整条 profile"}.get(
                             self.adv_meta.get("ri_denominator", "all"),
                             "全部条带")
            width_txt = "%d%%" % round(
                100 * (1 - 2 * float(self.adv_meta.get("roi_trim", 0.0))))
            self.adv_summary_var.set(
                "模型：%s；背景：%s；分母：%s；泳道宽度 %s；"
                "%d 泳道 / %d 条带；拟合回退 %d 条。"
                % (self.adv_meta.get("model", ""),
                   self.adv_meta.get("background", ""),
                   denom_txt, width_txt,
                   self.adv_meta.get("n_lanes", 0), len(rows), fb))
        else:
            self.adv_summary_var.set("没有结果：先标注条带再运行。")

    def _preview_advanced_profiles(self):
        if not self.adv_rows:
            self._run_advanced()
        if not self.adv_rows or suepa_quant is None:
            return
        path = os.path.join(BASE,
                            self.out_prefix + "_advanced_profiles_preview.png")
        try:
            suepa_quant.export_profiles_png(self.adv_profiles,
                                            self.adv_rows, path)
        except Exception as e:
            self._msg("生成 profile 失败：%s" % e)
            return
        try:
            os.startfile(path)
        except Exception:
            self._msg("已生成：%s" % path)

    def _export_advanced_dialog(self):
        if suepa_quant is None:
            self._msg("未找到 suepa_quant.py，无法导出进阶结果。")
            return
        if not self.adv_rows:
            self._run_advanced()
        if not self.adv_rows:
            self._msg("没有可导出的进阶结果。")
            return
        try:
            from tkinter import filedialog
        except Exception:
            filedialog = None
        try:
            import openpyxl  # noqa: F401
            excel_ok = True
        except Exception:
            excel_ok = False
        win = tk.Toplevel(self.root)
        win.title("导出进阶定量结果")
        win.geometry("560x470")
        win.transient(self.root)
        box = ttk.LabelFrame(win, text="输出格式", padding=(10, 8))
        box.pack(fill=tk.X, padx=12, pady=(12, 6))
        defaults = [("csv", "CSV 长表（每条带一行）", True),
                    ("json", "JSON（含参数与全部字段）", True),
                    ("xlsx", "Excel 工作簿（需 openpyxl）", excel_ok),
                    ("md", "Markdown 报告", True),
                    ("boxes", "条带框图 PNG", True),
                    ("profiles", "Lane profile 图 PNG", True)]
        fmt_vars = {}
        for i, (key, label, default) in enumerate(defaults):
            var = tk.BooleanVar(value=default)
            cb = ttk.Checkbutton(box, text=label, variable=var)
            cb.grid(row=i // 2, column=i % 2, sticky="w", padx=6, pady=4)
            if key == "xlsx" and not excel_ok:
                cb.state(["disabled"])
            fmt_vars[key] = var
        row = ttk.Frame(win)
        row.pack(fill=tk.X, padx=12, pady=4)
        ttk.Label(row, text="文件名前缀：").pack(side=tk.LEFT)
        prefix_var = tk.StringVar(value=self.out_prefix)
        ttk.Entry(row, textvariable=prefix_var).pack(
            side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))
        drow = ttk.Frame(win)
        drow.pack(fill=tk.X, padx=12, pady=4)
        ttk.Label(drow, text="输出文件夹：").pack(side=tk.LEFT)
        dir_var = tk.StringVar(value=BASE)
        ttk.Entry(drow, textvariable=dir_var).pack(
            side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))

        def browse():
            if filedialog is None:
                return
            p = filedialog.askdirectory(initialdir=dir_var.get() or BASE)
            if p:
                dir_var.set(p)

        ttk.Button(drow, text="选择…", command=browse).pack(side=tk.LEFT)
        open_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(win, text="导出后打开文件夹",
                        variable=open_var).pack(anchor="w", padx=18)
        status = tk.StringVar(value="选择格式后点“导出”。")
        ttk.Label(win, textvariable=status, style="Hint.TLabel",
                  wraplength=520, justify=tk.LEFT).pack(
            fill=tk.X, padx=12, pady=(4, 0))

        def do_export():
            formats = {k for k, v in fmt_vars.items() if v.get()}
            if not formats:
                status.set("至少选择一种格式。")
                return
            outdir = dir_var.get().strip() or BASE
            prefix = prefix_var.get().strip() or self.out_prefix
            try:
                out = suepa_quant.export_all(
                    self.adv_rows, self.adv_meta, self.rgb,
                    self.adv_lanes, self.adv_profiles,
                    outdir, prefix, formats)
            except Exception as e:
                status.set("导出失败：%s" % e)
                return
            status.set("已导出 %d 个文件到 %s" % (len(out), outdir))
            if open_var.get():
                try:
                    os.startfile(outdir)
                except Exception:
                    pass

        ttk.Button(win, text="导出", command=do_export).pack(
            side=tk.BOTTOM, pady=10)

    # -- 编辑 / 撤销按钮 ---------------------------------------------------
    def _require_state(self, allowed, msg):
        if self.state not in allowed:
            self._msg(msg)
            self._update_hud()
            return False
        return True

    def _ui_prev_lane(self):
        if not self._require_state(("bands",), "先进入③测量条带步骤。"):
            return
        if self.pending_top is not None:
            self.pending_top = None
            self._msg("已取消未完成的上边缘。")
        elif self.cur > 0:
            self.cur -= 1
            self.next_band_msg()
        else:
            self._msg("已经是第一条泳道。")
        self._update_hud()
        self.redraw()

    def _ui_next_lane(self):
        if not self._require_state(("bands",), "先进入③测量条带步骤。"):
            return
        if self.pending_top is not None:
            self.pending_top = None
            self._msg("未完成的上边缘已取消：一条带需要依次点上下边缘。")
        else:
            self.advance_lane()
        self._update_hud()
        self.redraw()

    def _ui_skip_lane(self):
        if not self._require_state(("bands",), "先进入③测量条带步骤。"):
            return
        self.pending_top = None
        self.advance_lane(skip=True)
        self._update_hud()
        self.redraw()

    def _ui_undo_lane(self):
        if not self._require_state(("lanes",),
                                   "只有②划分泳道步骤可以撤销泳道。"):
            return
        if self.model.lanes:
            self.model.lanes.pop()
            self.model.lane_labels.pop(len(self.model.lanes), None)
            self._msg("已撤销上一条泳道。")
        else:
            self._msg("还没有泳道可撤销。")
        self._refresh_band_tree()
        self._refresh_marker_ui()
        self._update_hud()
        self.redraw()

    def _ui_undo_band(self):
        if not self._require_state(("bands",), "先进入③测量条带步骤。"):
            return
        b = self.model.pop_band(self.cur)
        if b is None:
            self._msg("当前泳道没有可撤销的条带。")
        else:
            self._msg("已撤销泳道 %s 最后添加的条带。" % self._cur_label())
        self._refresh_band_tree()
        self._refresh_marker_ui()
        self._update_hud()
        self.redraw()

    def _ui_clear_lane(self):
        if not self._require_state(("bands",), "先进入③测量条带步骤。"):
            return
        self.model.clear_bands(self.cur)
        self._msg("已清空泳道 %s 的所有条带。" % self._cur_label())
        self._refresh_band_tree()
        self._refresh_marker_ui()
        self._update_hud()
        self.redraw()

    def _ui_cancel_pending(self):
        if self.pending_top is None:
            self._msg("当前没有未完成的上边缘。")
        else:
            self.pending_top = None
            self._msg("已取消未完成的上边缘。")
        self._update_hud()
        self.redraw()

    def _ui_reset_ref(self):
        if self.state not in ("lanes", "bands"):
            self._msg("先进入泳道或条带步骤，再重设参考线。")
            self._update_hud()
            return
        self._ref_return = self.state
        self.state = "ref"
        self.pending_top = None
        self._msg("重新设定参考线：点击新的加样位置；"
                  "Enter 使用 y=0；Esc 取消。")
        self._update_hud()
        self.redraw()

    def _ui_start_dye(self):
        if self.state == "crop":
            self._msg("先完成或取消裁剪，再标注指示剂前沿。")
            self._update_hud()
            return
        if self.state == "dye":
            self._msg("已经在标注模式：直接在图上点前沿位置。")
            self._update_hud()
            return
        self._state_before_dye = self.state
        self.state = "dye"
        self.pending_top = None
        self._msg("现在在图上点一下指示剂前沿的水平位置；Esc 取消；"
                  "也可以回到“条带标注”页直接输入 mm。")
        self._update_hud()
        self.redraw()

    def _goto_step(self, n):
        """自由切换步骤：先退出临时的裁剪/指示剂/删除/命名模式，
        再进入目标步骤；任何步骤都能回到③补标条带。"""
        if self.state == "crop":
            try:
                self.cancel_crop()
            except Exception:
                self.state = "bands" if self.model.lanes else "lanes"
        if self.state == "dye":
            self.state = self._state_before_dye or "bands"
            self._state_before_dye = None
        if self.state == "delete":
            self.state = self._state_before_delete or "bands"
            self._state_before_delete = None
        if self.state == "names":
            self.state = self._state_before_names or "bands"
            self._state_before_names = None
        self.pending_top = None

        if n == 1:
            self._ref_return = ("bands" if self.model.bands else
                                ("lanes" if self.model.lanes else None))
            self.state = "ref"
            self._msg("第 1 步：点击新的加样参考线；Enter 用 y=0；Esc 返回。")
        elif n == 2:
            self.state = "lanes"
            self.cur = 0
            self._msg("第 2 步：在现有泳道右侧点击可追加泳道；"
                      "Enter 进入条带测量。已有泳道和条带不会丢失。")
        elif n == 3:
            if not self.model.lanes:
                self._msg("还没有泳道：先完成第 2 步。")
                self.state = "lanes"
            else:
                self.state = "bands"
                if not (0 <= self.cur < len(self.model.lanes)):
                    self.cur = 0
                self._msg("第 3 步：点击任意泳道的条带上下边缘；"
                          "点其他泳道可切换；漏标的条带可在这里补。")
        elif n == 4:
            self.notebook.select(self.quant_tab)
            self._refresh_quant_summary()
            self._msg("第 4 步：在“Marker / 定量”里填写 Marker 分子量。")
        elif n == 5:
            if not self.model.bands:
                self._msg("还没有条带：先完成第 3 步。")
                self.state = "bands" if self.model.lanes else "lanes"
            else:
                self.start_naming()
                return
        elif n == 6:
            self.notebook.select(self.output_tab)
            self._refresh_quant_summary()
            self._msg("第 6 步：选择输出图层；保存 PNG/CSV，"
                      "或打开进阶定量导出。")
        self._update_hud()
        self.redraw()

    def _ui_resume_editing(self):
        if self.state != "done":
            self._msg("当前已经在编辑状态。")
            self._update_hud()
            return
        self.state = "bands"
        self.cur = 0
        self._msg("已返回③测量条带；修改后点“保存 PNG / CSV”更新。")
        self._update_hud()
        self.redraw()

    # -- 图片处理 ---------------------------------------------------------
    def _save_current_gel(self):
        """把当前图像写成 <前缀>_gel_flipped.png，供之后 --from-csv 使用。"""
        try:
            path = os.path.join(BASE, self.out_prefix + "_gel_flipped.png")
            ok, buf = cv2.imencode(".png", self.rgb)
            if ok:
                buf.tofile(path)
        except Exception as e:
            print("保存当前凝胶图失败:", e)

    def _ui_open_saved(self):
        try:
            from tkinter import filedialog
        except Exception:
            self._msg("当前环境不支持文件对话框。")
            self._update_hud()
            return
        path = filedialog.askopenfilename(
            title="选择已保存的测量 CSV",
            initialdir=BASE,
            filetypes=[("SUEPA measurements",
                        "*_lane_measurements.csv"),
                       ("CSV", "*.csv"), ("All files", "*.*")])
        if not path:
            return
        try:
            model, color, prefix = load_from_csv(path)
        except SystemExit as e:
            self._msg("无法载入：%s" % e)
            self._update_hud()
            return
        except Exception as e:
            self._msg("无法载入：%s" % e)
            self._update_hud()
            return
        self.model = model
        self.rgb = color
        self.H, self.W = color.shape[:2]
        self.out_prefix = prefix
        self.src_path = path
        self.state = "bands"
        self.cur = 0
        self.pending_top = None
        self.hover = -1
        self.hover_uid = None
        self.selected_uid = None
        self.saved = False
        self._kda_prompted = False
        self._state_before_names = None
        self._state_before_delete = None
        self._state_before_crop = None
        self._state_before_dye = None
        self.crop_start = None
        self.crop_rect = None
        rect = getattr(self.model, "crop_rect", None)
        self._img_x0 = float(rect[0]) if rect else 0.0
        self._img_y0 = float(rect[1]) if rect else 0.0
        self._view_margin = 0.10 * self.W
        try:
            self.mw_unit_var.set(self.model.mw_unit)
            self.marker_mw_label.configure(
                text="分子量（%s，从上到下，逗号分隔）："
                     % self.model.mw_unit)
            self.band_tree.heading("kda", text=self.model.mw_unit)
            self.root.title("SUEPA %s - 凝胶标注 - %s"
                            % (__version__, os.path.basename(path)))
        except Exception:
            pass
        self.fit_view()
        self._refresh_band_tree()
        self._refresh_marker_ui()
        self._refresh_lane_name_ui()
        self._refresh_quant_summary()
        self._update_hud()
        self.redraw()
        self._msg("已载入已有标注：%s；修改后点“保存 PNG / CSV”。"
                  % os.path.basename(path))

    def _ui_flip_image(self):
        n = len(self.model.lanes)
        self.rgb = np.ascontiguousarray(self.rgb[:, ::-1])
        for l in self.model.lanes:
            l["x"] = self.W - l["x"]
        self.model.lanes.reverse()
        self.model.lane_labels = {n - 1 - i: v
                                  for i, v in self.model.lane_labels.items()}
        self.model.bands = {n - 1 - i: bs
                            for i, bs in self.model.bands.items()}
        self.model.marker_kda = {n - 1 - i: v
                                 for i, v in self.model.marker_kda.items()}
        self.model.skipped = {n - 1 - i for i in self.model.skipped}
        if n and self.state in ("bands", "names", "delete"):
            self.cur = max(0, min(n - 1 - self.cur, n - 1))
        # 当前图像已经是翻转后的，旧裁剪坐标不再适用；直接保存当前图。
        self.model.crop_rect = None
        self._img_x0 = 0.0
        self._img_y0 = 0.0
        self._save_current_gel()
        self.fit_view()
        self._msg("已水平翻转图像%s。" %
                  ("，泳道已按从左到右重新编号" if n else ""))
        self._refresh_band_tree()
        self._refresh_marker_ui()
        self._update_hud()
        self.redraw()

    # -- 点选删除条带 -----------------------------------------------------
    def start_delete_band(self):
        if not self.model.lanes:
            self._msg("还没有泳道和条带。")
            self._update_hud()
            return
        self._state_before_delete = self.state
        self.state = "delete"
        self.pending_top = None
        self.selected_uid = None
        self.hover_uid = None
        self._msg("删除模式：点击要删除的条带；Esc 取消。")
        self._update_hud()
        self.redraw()

    def _delete_band_at(self, x, y):
        lane, band = self._band_at(x, y)
        if band is None:
            self._msg("请点在条带上；Esc 取消删除模式。")
            self._update_hud()
            self.redraw()
            return
        self.model.remove_band(lane, band["uid"])
        self.state = self._state_before_delete or "bands"
        self._state_before_delete = None
        self.selected_uid = None
        self.hover_uid = None
        self._msg("已删除泳道 %s 的一条带。" % self.model.labels()[lane])
        self._refresh_band_tree()
        self._refresh_marker_ui()
        self._update_hud()
        self.redraw()

    def _on_name_clicked(self):
        self.start_naming()

    def _on_delete_label_clicked(self, event=None):
        if self.selected_uid is None:
            self._msg("先在条带列表或图上选中一条带，再删除名称。")
            self._update_hud()
            self.redraw()
            return
        if self.selected_uid in self.model.band_labels:
            del self.model.band_labels[self.selected_uid]
            self._msg("已删除所选条带的名称。")
            if hasattr(self, "name_var"):
                self.name_var.set("")
        else:
            self._msg("所选条带没有名称标注。")
        self._refresh_band_tree()
        self._refresh_marker_ui()
        self._update_hud()
        self.redraw()

    def _on_save_clicked(self, event=None):
        if not self.model.lanes:
            self._msg("还没有泳道和条带，无法保存。")
            self._update_hud()
            return
        self.finish(close=False)

    def _on_close_clicked(self, event=None):
        self._close_window()

    def _close_window(self):
        try:
            self.root.destroy()
        except Exception:
            pass

    def _on_window_close(self):
        if not self.saved and self.model.lanes:
            print("窗口已关闭；本次未保存。")
        self._close_window()

    # -- 条带命名 ---------------------------------------------------------
    def start_naming(self):
        if not self.model.lanes:
            self._msg("先完成泳道和条带测量，再命名条带。")
            self._update_hud()
            return
        if self.state != "names":
            self._state_before_names = self.state
        self.state = "names"
        self.pending_top = None
        self.hover = -1
        self.hover_uid = None
        self.fit_view()
        self._msg("命名模式：点击一条带；输入名称，可勾选“显示分子量”；"
                  "Esc 返回，Delete 删除所选名称。")
        self._update_hud()
        self.redraw()

    def _band_at(self, x, y):
        lane = self._lane_at(x)
        if lane < 0:
            return -1, None
        best = None
        for b in self.model.bands.get(lane, []):
            if b["top"] - 4 <= y <= b["bottom"] + 4:
                return lane, b
            d = abs(y - b["center"])
            if best is None or d < best[0]:
                best = (d, b)
        if best is not None and best[0] <= max(14.0, 0.03 * self.H):
            return lane, best[1]
        return lane, None

    def _edit_band_label(self, lane, band):
        uid = band["uid"]
        existing = self.model.band_labels.get(uid)
        kda, extrap = self.model.estimate_kda(band["dist_val"])
        if kda is not None:
            mw_text = "%s %s %s%s" % (
                "~" if extrap else "≈", format_kda(kda),
                self.model.mw_unit, "（外推）" if extrap else "")
        else:
            mw_text = ""
        side = (existing.get("side") if existing
                else self.label_default_side)
        if side not in ("left", "right"):
            side = "left"
        res = self._ask_label_dialog(
            name=existing.get("text", "") if existing else "",
            show_mw=(existing.get("show_mw", True)
                     if existing else bool(mw_text)),
            side=side, mw_text=mw_text, allow_delete=bool(existing))
        if res.get("action") == "cancel":
            return
        if res.get("action") == "delete" or (
                res.get("action") == "ok" and not res.get("name")):
            if uid in self.model.band_labels:
                del self.model.band_labels[uid]
                self._msg("已删除所选条带的名称。")
            else:
                self._msg("名称为空，未添加标注。")
            self.selected_uid = None
            return
        side = res["side"]
        if side == "auto":
            side = ("left" if self.model.lanes[lane]["x"] < self.W / 2
                    else "right")
        self.model.band_labels[uid] = {
            "text": res["name"],
            "side": side,
            "show_mw": bool(res.get("show_mw") and kda is not None),
            "color": (existing.get("color", "#000000")
                      if existing else self.name_color),
        }
        mw_note = ""
        if self.model.band_labels[uid]["show_mw"]:
            mw_note = "，%s %s %s" % (
                "~" if extrap else "≈", format_kda(kda),
                self.model.mw_unit)
        self._msg("已标注“%s”（%s侧%s）。" % (
            res["name"], "左" if side == "left" else "右", mw_note))
        self.fit_view()

    def _ask_label_dialog(self, name="", show_mw=True, side="left",
                          mw_text="", allow_delete=False):
        try:
            import tkinter as tk
        except Exception:
            self._msg("无法打开输入框。")
            return {"action": "cancel"}
        root = tk.Tk()
        root.withdraw()
        top = tk.Toplevel(root)
        top.title("条带名称标注")
        try:
            top.attributes("-topmost", True)
        except Exception:
            pass
        tk.Label(top, text="名称（如 p53、LC3-II）：").grid(
            row=0, column=0, sticky="w", padx=10, pady=(10, 2))
        name_var = tk.StringVar(value=name)
        entry = tk.Entry(top, textvariable=name_var, width=30)
        entry.grid(row=0, column=1, padx=10, pady=(10, 2))
        mw_var = tk.BooleanVar(value=bool(show_mw and mw_text))
        mw_label = "显示计算分子量"
        mw_label += ("（%s）" % mw_text) if mw_text else \
            "（Marker 不足，暂不可用）"
        mw_cb = tk.Checkbutton(top, text=mw_label, variable=mw_var)
        if not mw_text:
            mw_cb.config(state="disabled")
        mw_cb.grid(row=1, column=0, columnspan=2, sticky="w", padx=10)
        side_var = tk.StringVar(
            value=side if side in ("left", "right", "auto") else "left")
        side_frame = tk.Frame(top)
        side_frame.grid(row=2, column=0, columnspan=2, sticky="w",
                        padx=10, pady=4)
        tk.Label(side_frame, text="标注侧：").pack(side="left")
        tk.Radiobutton(side_frame, text="左侧", variable=side_var,
                       value="left").pack(side="left")
        tk.Radiobutton(side_frame, text="右侧", variable=side_var,
                       value="right").pack(side="left")
        tk.Radiobutton(side_frame, text="自动（就近）", variable=side_var,
                       value="auto").pack(side="left")
        result = {"action": "cancel", "name": "", "show_mw": False,
                  "side": side_var.get()}

        def ok(event=None):
            result.update(action="ok", name=name_var.get().strip(),
                          show_mw=bool(mw_var.get()),
                          side=side_var.get())
            top.destroy()

        def delete(event=None):
            result["action"] = "delete"
            top.destroy()

        def cancel(event=None):
            result["action"] = "cancel"
            top.destroy()

        btns = tk.Frame(top)
        btns.grid(row=3, column=0, columnspan=2, pady=10)
        tk.Button(btns, text="确定", width=8, command=ok).pack(
            side="left", padx=4)
        if allow_delete:
            tk.Button(btns, text="删除", width=8, command=delete).pack(
                side="left", padx=4)
        tk.Button(btns, text="取消", width=8, command=cancel).pack(
            side="left", padx=4)
        top.bind("<Return>", ok)
        top.bind("<Escape>", cancel)
        entry.focus_set()
        entry.select_range(0, "end")
        root.update()
        top.grab_set()
        root.wait_window(top)
        root.destroy()
        self._dialog_closed_at = time.time()
        return result

    def _label_margin(self):
        m = 0.10 * self.W
        if (self.opts.get("band_names", True)
                and self.model.band_labels
                and not self.opts.get("labels_inside", True)):
            m = max(m, 0.30 * self.W)
        if self.opts.get("marker_ruler", True):
            m = max(m, 0.12 * self.W)
        return m

    def fit_view(self):
        m = self._label_margin()
        self.view = [-m, self.W + m, float(self.H), 0.0]

    def _update_hud(self):
        order = {"ref": 0, "lanes": 1, "bands": 2, "names": 4, "done": 5}
        state = self.state
        if state in ("crop", "dye"):
            state = (self._state_before_crop or self._state_before_dye
                     or "bands")
        elif state == "delete":
            state = self._state_before_delete or "bands"
        idx = order.get(state, 2)

        pending = []
        if self.state in ("bands", "names", "done", "delete"):
            pending = self._pending_kda_lanes()
        marker_ready = (any(self.model.marker_kda.values())
                        and not pending)

        for i, lbl in enumerate(self.step_labels):
            if self.state == "done" or i < idx:
                style = "StepDone.TLabel"
            elif i == idx:
                style = "StepCurrent.TLabel"
            else:
                style = "Step.TLabel"
            lbl.configure(style=style)

        # 第 4 步单独反映 Marker 分子量是否补齐
        if self.state != "done" and len(self.step_labels) > 3:
            t4 = self.step_labels[3]
            if marker_ready:
                t4.configure(style="StepDone.TLabel")
            elif pending and self.state in ("bands", "names"):
                t4.configure(style="StepCurrent.TLabel")
            elif idx <= 3:
                t4.configure(style="Step.TLabel")

        self.status_var.set(textwrap.fill(self.msg, 90))
        self.help_text.set_visible(self.help_visible)
        self._update_dye_status()

    def _msg(self, text):
        self.msg = text
        self._update_hud()

    def band_prompt(self):
        if self.cur >= len(self.model.lanes):
            return ""
        label = self._cur_label()
        lane = self.model.lanes[self.cur]
        n = len(self.model.bands.get(self.cur, []))
        total = len(self.model.lanes)
        tag = "（Marker）" if lane["marker"] else ""
        if lane["marker"]:
            extra = "可连续测多条带，Enter/n 结束本泳道"
        else:
            extra = "点其他泳道可切换；Enter/n 结束本泳道"
        if self.cur == total - 1:
            extra += "；已是最后一条，q 保存退出"
        if n:
            k_hint = ("按 k 输入分子量（%s）；" % self.model.mw_unit
                      if lane["marker"] else "")
            return ("第 3 步：泳道 %s%s 已测 %d 条；继续点条带上边缘；%s%s"
                    % (label, tag, n, k_hint, extra))
        return ("第 3 步：泳道 %s%s（第 %d/%d 条）——点击最粗条带的上边缘；"
                "s 跳过；%s" % (label, tag, self.cur + 1, total, extra))

    def next_band_msg(self):
        self._msg(self.band_prompt())

    # -- 状态切换 ---------------------------------------------------------
    def set_reference(self, y):
        self.model.set_ref(float(np.clip(y, 0, self.H - 1)))
        # 命令行给的 dye front 距离要等参考线确定后才能换算成像素
        if self._dye_front_mm is not None and self.model.dye_front is None:
            self.model.dye_front = float(np.clip(
                self.model.ref_y + self._dye_front_mm / self.model.scale,
                0, self.H - 1))
            print("已按 %.2f %s 标注指示剂前沿: y=%.1f px"
                  % (self._dye_front_mm, self.model.unit,
                     self.model.dye_front))
            self._dye_front_mm = None
        if self._ref_return:
            self.state = self._ref_return
            self._ref_return = None
        else:
            self.state = "bands" if self.model.lanes else "lanes"
        if self.state == "bands":
            self.next_band_msg()
        else:
            self._msg("第 2 步：从左到右点击每条泳道的中心；"
                      "Enter 进入条带测量；u 撤销；m 设为 Marker。")

    def advance_lane(self, skip=False):
        i = self.cur
        if 0 <= i < len(self.model.lanes):
            if not self.model.bands.get(i) and not self.model.lanes[i]["marker"]:
                self.model.skipped.add(i)
        if self.cur + 1 >= len(self.model.lanes):
            # 最后一条泳道：不自动结束，交给用户按 q 明确保存
            self.pending_top = None
            self._msg("已是最后一条泳道（%s）。还可继续点击补测条带；"
                      "按 b 返回上一条；确认无误后按 q 保存退出。"
                      % self._cur_label())
            return
        self.cur += 1
        self.next_band_msg()

    # -- 应用内裁剪 -------------------------------------------------------
    def start_crop(self):
        self._state_before_crop = self.state
        self.state = "crop"
        self.pending_top = None
        self.hover = -1
        self.crop_start = None
        self.crop_rect = None
        extra = ""
        if self.model.lanes:
            extra = "（应用后会清除已点击的泳道和条带）"
        self._msg("裁剪：按住左键拖动，框选要保留的凝胶区域；"
                  "Enter 应用%s；Esc 取消。" % extra)
        self._update_hud()
        self.redraw()

    def cancel_crop(self):
        if self.state != "crop":
            self._msg("当前不在裁剪模式；先点“裁剪（框选）”。")
            self._update_hud()
            return
        self.state = self._state_before_crop or "ref"
        self._state_before_crop = None
        self.crop_start = None
        self.crop_rect = None
        self._msg("已取消裁剪。")
        self._update_hud()
        self.redraw()

    def apply_crop(self):
        if self.state != "crop":
            self._msg("先点“裁剪（框选）”进入裁剪模式。")
            self._update_hud()
            return
        rect = self.crop_rect
        if not rect:
            self._msg("请先按住左键拖出一个矩形，再点“应用裁剪”。")
            return
        x0, y0, x1, y1 = rect
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        x0 = int(max(0, min(round(x0), self.W - 2)))
        x1 = int(max(1, min(round(x1), self.W)))
        y0 = int(max(0, min(round(y0), self.H - 2)))
        y1 = int(max(1, min(round(y1), self.H)))
        w, h = x1 - x0, y1 - y0
        if w < 20 or h < 20:
            self._msg("裁剪区域太小（至少 20×20 像素），请重新框选。")
            return

        self.rgb = np.ascontiguousarray(self.rgb[y0:y1, x0:x1])
        self.H, self.W = self.rgb.shape[:2]
        self.model.W = float(self.W)
        # 当前图像已经裁剪好；保存成 _gel_flipped.png 后，下次
        # --from-csv 直接使用这张图，不需要再叠加 crop_rect。
        self.model.crop_rect = None
        self._img_x0 = 0.0
        self._img_y0 = 0.0
        self._save_current_gel()
        self.model.lanes = []
        self.model.lane_labels = {}
        self.model.bands = {}
        self.model.skipped = set()
        self.model.marker_kda = {}
        self.model.band_labels = {}
        self.selected_uid = None
        self.hover_uid = None
        self.model.ref_y = 0.0
        if self.model.dye_front is not None:
            dy = self.model.dye_front - y0
            self.model.dye_front = dy if 0 <= dy <= h else None
        self.cur = 0
        self.hover = -1
        self._ref_return = None
        self._view_margin = 0.10 * self.W
        self.view = [-self._view_margin, self.W + self._view_margin,
                     float(self.H), 0.0]
        self.state = "ref"
        self._state_before_crop = None
        self.crop_start = None
        self.crop_rect = None
        self._msg("已裁剪：只显示框选范围（%d×%d 像素）。"
                  "请重新点击加样参考线。" % (self.W, self.H))
        self._refresh_band_tree()
        self._refresh_marker_ui()
        self._refresh_quant_summary()
        self._update_hud()
        self.redraw()

    def finish(self, close=False):
        if self.state != "done":
            self.state = "done"
            self.pending_top = None
            self.hover = -1
            self.hover_uid = None
            if self.kda_arg:
                apply_kda_values(self.model, self.kda_arg,
                                 only_missing=True)
                self.kda_arg = None
            if not self._kda_prompted:
                # 第 4 步：保存前询问尚未填写的边缘 Marker 分子量
                self.prompt_missing_kda()
                self._kda_prompted = True
        self.save_outputs(force=True)
        self._msg("已按当前显示设置保存 PNG / CSV。可在右侧勾选图层后"
                  "点“保存”更新；按 q 或 Enter 关闭窗口。")
        self._update_hud()
        self.redraw()
        if close:
            self._close_window()

    def save_outputs(self, force=False):
        if self.saved and not force:
            return
        self.saved = True
        save_outputs(self.rgb, self.model, self.out_prefix, self.opts)

    def _ask_dialog(self, title, prompt, initial):
        try:
            import tkinter as tk
            from tkinter import simpledialog
        except Exception:
            self._msg("无法打开输入框；可在命令行用 --marker-kda 指定。")
            return None
        root = tk.Tk()
        root.withdraw()
        try:
            root.attributes("-topmost", True)
        except Exception:
            pass
        root.update()
        try:
            val = simpledialog.askstring(title, prompt,
                                         initialvalue=initial, parent=root)
        except Exception:
            val = None
        root.destroy()
        # 记录关闭时刻：输入框确认用的 Enter 可能被主窗口再次收到
        self._dialog_closed_at = time.time()
        return val

    def edit_kda(self, note=""):
        """为当前 Marker 泳道输入各条带的分子量。"""
        if not self.model.lanes:
            return
        if not self.model.lanes[self.cur]["marker"]:
            self._msg("当前泳道不是 Marker；先按 m 设为 Marker，再按 k。")
            return
        bs = self.model.bands.get(self.cur, [])
        if not bs:
            self._msg("当前 Marker 泳道还没有条带；先测至少一条带。")
            return
        n = len(bs)
        initial = ""
        if self.cur in self.model.marker_kda:
            initial = ", ".join("%g" % v for v in self.model.marker_kda[self.cur])
        text = self._ask_dialog(
            "Marker 相对分子质量",
            "%s按从上到下的顺序输入 %d 个分子量（%s），用逗号或空格分隔。\n"
            "当前泳道 %s，共 %d 条带；留空或取消则跳过。"
            % (note, n, self.model.mw_unit, self._cur_label(), n),
            initial)
        if text is None or not text.strip():
            return
        try:
            vals = parse_kda(text)
        except ValueError:
            self._msg("格式不对：请输入用逗号分隔的数字，例如 180,130,100。")
            return
        if len(vals) != n:
            self._msg("输入了 %d 个值，但当前泳道有 %d 条带；请按条带数输入。"
                      % (len(vals), n))
            return
        if not self.model.set_marker_kda(self.cur, vals):
            self._msg("分子量必须为正数，且数量要与条带数一致。")
            return
        self._msg("已为泳道 %s 的 %d 条带设置分子量：%s %s；"
                  "标注图会在最%s侧生成 %s 标尺。"
                  % (self._cur_label(), n,
                     ", ".join("%g" % v for v in vals),
                     self.model.mw_unit,
                     "左" if self.model.lanes[self.cur]["x"] < self.W / 2
                     else "右", self.model.mw_unit))
        self._refresh_band_tree()
        self._refresh_quant_summary()
        self.redraw()

    def _pending_kda_lanes(self):
        """靠近图像左右边缘、有条带但还没填分子量的 Marker 泳道。"""
        pending = []
        for i, l in enumerate(self.model.lanes):
            if not (l["marker"] and self.model.bands.get(i)):
                continue
            if i in self.model.marker_kda:
                continue
            if l["x"] <= 0.15 * self.W or l["x"] >= 0.85 * self.W:
                pending.append(i)
        return pending

    def prompt_missing_kda(self):
        """保存前依次询问尚未填写的边缘 Marker 分子量。"""
        pending = self._pending_kda_lanes()
        total = len(pending)
        for n, i in enumerate(pending, 1):
            self.cur = i
            self._update_hud()
            self.edit_kda(note="【第 %d/%d 个 Marker 泳道】" % (n, total))
        if self.model.lanes:
            self.cur = min(self.cur, len(self.model.lanes) - 1)

    # -- 鼠标 -------------------------------------------------------------
    def on_click(self, event):
        if (event.button != 1 or event.inaxes is not self.ax
                or event.xdata is None):
            return
        x, y = float(event.xdata), float(event.ydata)

        if self.help_visible:
            self.help_visible = False
            self._update_hud()
            self.redraw()
            return

        if self.state == "crop":
            self.crop_start = (x, y)
            self.crop_rect = [x, y, x, y]
            self.redraw()
            return

        if self.state == "dye":
            self.model.dye_front = y
            self.state = self._state_before_dye or "bands"
            self._state_before_dye = None
            d_val = (y - self.model.ref_y) * self.model.scale
            self._msg("已标注指示剂前沿：y=%.0f px，距加样参考线 %.2f %s。"
                      "按 t 可重新设置，Delete 移除。"
                      % (y, d_val, self.model.unit))
            self._update_hud()
            self.redraw()
            return

        if self.state == "delete":
            self._delete_band_at(x, y)
            return

        if self.state == "names":
            lane, band = self._band_at(x, y)
            if band is None:
                self._msg("请点在条带上（上下边缘之间或中心附近）。")
                self.redraw()
                return
            self.selected_uid = band["uid"]
            self._load_band_into_form(lane, band)
            self._refresh_band_tree()
            self._refresh_marker_ui()
            self._update_hud()
            self.redraw()
            return

        if self.state == "ref":
            self.set_reference(y)

        elif self.state == "lanes":
            if self.model.lanes and x <= self.model.lanes[-1]["x"] + 5:
                self._msg("请按从左到右的顺序点击（当前点应在上一泳道右侧）。")
                self.redraw()
                return
            self.model.lanes.append({"x": x, "marker": False})
            self._refresh_marker_ui()
            self._msg("已添加 %d 条泳道；继续点击或按 Enter 进入条带测量；"
                      "u 撤销；m 把最后一条设为 Marker。"
                      % len(self.model.lanes))

        elif self.state == "bands":
            lane = self._lane_at(x)
            if lane < 0:
                self._msg("请点在泳道范围内。")
                self.redraw()
                return

            if self.pending_top is not None and lane != self.cur:
                # 先切换泳道，未完成的上边缘作废
                self.pending_top = None
                self.cur = lane
                self._msg("已切换到泳道 %s（上一条未完成的条带已取消）。"
                          % self._cur_label())
                self.redraw()
                return

            if lane != self.cur and self.pending_top is None:
                self.cur = lane
                self.next_band_msg()
                self._msg("已选择泳道 %s。点击条带上边缘开始测量；m 设为 Marker。"
                          % self._cur_label())
                self.redraw()
                return

            if self.pending_top is None:
                self.pending_top = y
                self._msg("已记录上边缘 y=%.0f：再点同一条带的下边缘；"
                          "Esc 取消。" % y)
            else:
                top, bottom = sorted((self.pending_top, y))
                if bottom - top < 3:
                    self._msg("条带厚度过小（<3 px），请重新点击上边缘。")
                    self.pending_top = None
                    self.redraw()
                    return
                b = self.model.add_band(self.cur, top, bottom)
                self.pending_top = None
                self._refresh_band_tree()
                self._refresh_marker_ui()
                label = self._cur_label()
                lane_is_marker = self.model.lanes[self.cur]["marker"]
                if lane_is_marker:
                    self._msg("泳道 %s（Marker）已测第 %d 条带（距离 %.2f %s）。"
                              "继续点下一条带，或按 Enter/n 结束本泳道。"
                              % (label, len(self.model.bands[self.cur]),
                                 b["dist_val"], self.model.unit))
                else:
                    nxt = self.cur + 1
                    if nxt >= len(self.model.lanes):
                        # 最后一条泳道：不自动结束，等用户按 q 明确保存
                        self._msg("泳道 %s 已记录（距离 %.2f %s）。"
                                  "已是最后一条泳道；可继续补测条带，"
                                  "按 b 返回上一条，确认后按 q 保存退出。"
                                  % (label, b["dist_val"],
                                     self.model.unit))
                        self.redraw()
                        return
                    self.cur = nxt
                    self.next_band_msg()
                    self._msg("泳道 %s 已记录（距离 %.2f %s）；下一条：泳道 %s。"
                              % (label, b["dist_val"], self.model.unit,
                                 self._cur_label()))

        self.redraw()

    def on_motion(self, event):
        if self.help_visible:
            return
        if self.state == "crop":
            if self.crop_start is None or event.xdata is None:
                return
            x0, y0 = self.crop_start
            self.crop_rect = [x0, y0, float(event.xdata), float(event.ydata)]
            self.redraw()
            return
        if self.state in ("names", "delete"):
            if event.inaxes is not self.ax or event.xdata is None:
                new_uid = None
            else:
                _, band = self._band_at(float(event.xdata),
                                        float(event.ydata))
                new_uid = band["uid"] if band else None
            if new_uid != self.hover_uid:
                self.hover_uid = new_uid
                self.redraw()
            return
        if self.state != "bands":
            return
        if event.inaxes is not self.ax or event.xdata is None:
            new = -1
        else:
            new = self._lane_at(float(event.xdata))
        if new != self.hover:
            self.hover = new
            self.redraw()

    def on_release(self, event):
        if self.state != "crop" or self.crop_start is None:
            return
        self.crop_start = None
        r = self.crop_rect
        if r:
            w = abs(r[2] - r[0])
            h = abs(r[3] - r[1])
            if w >= 20 and h >= 20:
                self._msg("已框选 %d×%d 像素；Enter 应用（只显示该范围），"
                          "Esc 取消，可重新拖拽。" % (round(w), round(h)))
            else:
                self._msg("框选范围太小；请按住左键重新拖拽。")
        self.redraw()

    def on_scroll(self, event):
        if event.inaxes is not self.ax or event.xdata is None:
            return
        scale = 1.2 if event.button == "up" else 1.0 / 1.2
        x, y = float(event.xdata), float(event.ydata)
        x0, x1, y0, y1 = self.view
        new_w = (x1 - x0) * scale
        if new_w < 40 or new_w > self.W * 2.2:
            return
        self.view = [
            x + (x0 - x) * scale,
            x + (x1 - x) * scale,
            y + (y0 - y) * scale,
            y + (y1 - y) * scale,
        ]
        self.redraw()

    # -- 键盘 -------------------------------------------------------------
    def on_key(self, event):
        k = (event.key or "").lower()

        # 输入框刚关闭时，确认用的 Enter 可能被主窗口再收到一次，
        # 若此时已完成会被误判为“关闭窗口”，短暂忽略。
        if (k in ("enter", "return")
                and time.time() - self._dialog_closed_at < 0.5):
            return

        # 裁剪模式：只响应确认 / 取消
        if self.state == "crop":
            if k in ("enter", "return"):
                self.apply_crop()
            elif k == "escape":
                self.cancel_crop()
            return

        # 设置指示剂前沿：点击确定位置，Esc 取消，Delete 移除
        if self.state == "dye":
            if k == "escape":
                self.state = self._state_before_dye or "bands"
                self._msg("已取消设置指示剂前沿。")
            elif k in ("delete", "backspace"):
                self.model.dye_front = None
                self.state = self._state_before_dye or "bands"
                self._msg("已移除指示剂前沿标注。")
            elif k in ("enter", "return"):
                self._msg("请点击指示剂前沿所在的水平位置；Esc 取消。")
            self._update_hud()
            self.redraw()
            return

        if k in ("h", "?"):
            self.help_visible = not self.help_visible
            self._update_hud()
            self.redraw()
            return

        if k == "escape":
            if self.help_visible:
                self.help_visible = False
            elif self.state == "names":
                self.state = self._state_before_names or "bands"
                self._state_before_names = None
                self.selected_uid = None
                self.hover_uid = None
                self._msg("已退出命名模式。")
            elif self.state == "delete":
                self.state = self._state_before_delete or "bands"
                self._state_before_delete = None
                self.selected_uid = None
                self.hover_uid = None
                self._msg("已取消删除模式。")
            elif self.pending_top is not None:
                self.pending_top = None
                self._msg("已取消未完成的上边缘。")
            elif self.state == "ref" and self._ref_return:
                self.state = self._ref_return
                self._ref_return = None
                if self.state == "bands":
                    self.next_band_msg()
                else:
                    self._msg("已取消重设参考线。")
            self._update_hud()
            self.redraw()
            return

        # 删除模式：只响应点选、退出、保存
        if self.state == "delete":
            if k == "q":
                self.finish(close=False)
            elif k in ("enter", "return"):
                self._msg("删除模式：点击要删除的条带；Esc 取消。")
                self._update_hud()
            elif k == "r":
                self.fit_view()
                self._update_hud()
                self.redraw()
            return

        # 命名模式：只响应点选、删除、退出、保存与视图操作
        if self.state == "names":
            if k in ("delete", "backspace"):
                self._on_delete_label_clicked()
            elif k == "l":
                self.state = self._state_before_names or "bands"
                self._state_before_names = None
                self.selected_uid = None
                self.hover_uid = None
                self._msg("已退出命名模式。")
                self._update_hud()
                self.redraw()
            elif k in ("enter", "return"):
                self._msg("命名模式：点击条带；Esc 返回。")
                self._update_hud()
            elif k == "q":
                self.finish(close=False)
            elif k == "r":
                self.fit_view()
                self._update_hud()
                self.redraw()
            return

        if k in ("enter", "return", "n"):
            if self.state == "ref":
                self.set_reference(0.0)
            elif self.state == "lanes":
                if not self.model.lanes:
                    self._msg("至少点击一条泳道。")
                else:
                    self.state = "bands"
                    self.cur = 0
                    self.next_band_msg()
            elif self.state == "bands":
                if self.pending_top is not None:
                    self.pending_top = None
                    self._msg("未完成的上边缘已取消：一条带需要依次点击"
                              "上边缘和下边缘，只点一次不会显示。")
                    self.redraw()
                    return
                self.advance_lane()
            elif self.state == "done":
                self._close_window()
                return

        elif k == "m":
            if self.state == "lanes" and self.model.lanes:
                self.model.lanes[-1]["marker"] = \
                    not self.model.lanes[-1]["marker"]
                self._msg("最后一条泳道已%s Marker。"
                          % ("设为" if self.model.lanes[-1]["marker"]
                             else "取消"))
            elif self.state == "bands" and self.model.lanes:
                self.model.lanes[self.cur]["marker"] = \
                    not self.model.lanes[self.cur]["marker"]
                self.pending_top = None
                is_m = self.model.lanes[self.cur]["marker"]
                self._msg("泳道 %s 已%s Marker。%s"
                          % (self._cur_label(), "设为" if is_m else "取消",
                             self.band_prompt()))
            self._refresh_marker_ui()
            self._refresh_quant_summary()

        elif k == "k":
            if self.state == "bands":
                self.edit_kda()
            elif self.state == "lanes":
                self._msg("先按 Enter 进入条带测量；量完 Marker 泳道的条带后"
                          "按 k 输入分子量（也可在保存时统一填写）。")

        elif k == "u" and self.state == "lanes":
            if self.model.lanes:
                self.model.lanes.pop()
                self._msg("已撤销上一条泳道。")

        elif k == "s" and self.state == "bands":
            self.pending_top = None
            self.advance_lane(skip=True)

        elif k == "b" and self.state == "bands":
            if self.pending_top is not None:
                self.pending_top = None
                self._msg("已取消未完成的上边缘。")
            elif self.cur > 0:
                self.cur -= 1
                self.next_band_msg()
            else:
                self._msg("已经是第一条泳道。")

        elif k == "z" and self.state == "bands":
            b = self.model.pop_band(self.cur)
            if b is None:
                self._msg("当前泳道没有可撤销的条带。")
            else:
                self._msg("已撤销泳道 %s 最后添加的条带。%s"
                          % (self._cur_label(), self.band_prompt()))

        elif k == "d" and self.state == "bands":
            self.model.clear_bands(self.cur)
            self._msg("已清空泳道 %s 的所有条带。%s"
                      % (self._cur_label(), self.band_prompt()))

        elif k == "c" and self.state in ("ref", "lanes", "bands"):
            self.start_crop()

        elif k == "t" and self.state in ("lanes", "bands", "done"):
            self._state_before_dye = self.state
            self.state = "dye"
            self.pending_top = None
            self._msg("点击指示剂前沿（dye front）所在的水平位置；"
                      "Esc 取消；Delete 移除已有标注。")

        elif k == "f" and self.state in ("lanes", "bands"):
            self._ref_return = self.state
            self.state = "ref"
            self.pending_top = None
            self._msg("重新设定参考线：点击新的加样位置（已有距离会自动重算）；"
                      "Enter 使用 y=0；Esc 取消。")

        elif k == "l" and self.state in ("bands", "done"):
            self.start_naming()
            return

        elif k == "q":
            if self.state == "done" or not self.model.lanes:
                self._close_window()
                return
            self.finish(close=False)
            return

        elif k == "r":
            self.fit_view()

        elif k in ("left", "right", "up", "down"):
            dx = (self.view[1] - self.view[0]) * 0.1
            dy = (self.view[2] - self.view[3]) * 0.1
            if k == "left":
                self.view[0] -= dx
                self.view[1] -= dx
            elif k == "right":
                self.view[0] += dx
                self.view[1] += dx
            elif k == "up":
                self.view[2] -= dy
                self.view[3] -= dy
            elif k == "down":
                self.view[2] += dy
                self.view[3] += dy

        self._update_hud()
        self.redraw()

    # -- 绘制 -------------------------------------------------------------
    def redraw(self):
        self.ax.clear()
        draw_gel(self.ax, self.rgb, self.model, final=False,
                 cur=self.cur if self.state == "bands" else -1,
                 hover=self.hover, pending_top=self.pending_top,
                 opts=self.opts,
                 selected_uid=(self.selected_uid
                               if self.state == "names" else None),
                 hover_uid=(self.hover_uid
                            if self.state in ("names", "delete")
                            else None))
        if self.state == "crop" and self.crop_rect:
            x0, y0, x1, y1 = self.crop_rect
            self.ax.add_patch(Rectangle(
                (min(x0, x1), min(y0, y1)), abs(x1 - x0), abs(y1 - y0),
                fill=False, edgecolor="#1E88E5", lw=1.6, ls="--", zorder=30))
        self.ax.set_xlim(self.view[0], self.view[1])
        self.ax.set_ylim(self.view[2], self.view[3])
        self.canvas.draw_idle()


# ----------------------------------------------------------------------------
# 无交互示例
# ----------------------------------------------------------------------------
def run_demo(rgb_bgr, scale, unit, out_prefix, opts=None, mw_unit="kDa"):
    H, W = rgb_bgr.shape[:2]
    model = GelModel(W, scale, unit)
    model.mw_unit = mw_unit
    model.ref_y = 0.0

    centers = [50, 150, 250, 350, 450, 550,
               650, 750, 850, 950, 1050, 1150]
    model.lanes = [{"x": float(c), "marker": False} for c in centers]
    model.lanes[0]["marker"] = True
    model.lanes[-1]["marker"] = True

    # 示例条带（按当前自动检测的 FWHM 估计；仅用于看版式）
    bands = {
        1: (191, 209),
        2: (195, 211),
        3: (185, 205),
        4: (184, 212),
        5: (306, 328),
        6: (333, 345),
        7: (335, 353),
        8: (342, 352),
        9: (344, 354),
    }
    for i, (t, b) in bands.items():
        model.add_band(i, t, b)

    # 最后一条样品泳道没有条带
    model.skipped.add(10)
    model.dye_front = 430.0

    # 给两条带加名称，演示“条带名称”图层
    for lane, text in ((1, "target"), (5, "loading")):
        bs = model.bands.get(lane)
        if bs:
            b = sorted(bs, key=lambda x: x["center"])[0]
            model.band_labels[b["uid"]] = {
                "text": text, "side": "right", "show_mw": False,
            }

    save_outputs(rgb_bgr, model, out_prefix + "_demo", opts=opts)


# ----------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(
        description="凝胶图像泳道与条带交互标注")
    ap.add_argument("--src", default=None,
                    help="图片路径；省略时弹出文件选择框（默认脚本文件夹）")
    ap.add_argument("--out-prefix", default=None,
                    help="输出文件名前缀（默认为图片文件名）")
    ap.add_argument("--rectify", action="store_true",
                    help="启用自动提取凝胶区域（自动找四角 + 透视校正）；"
                         "默认关闭，直接使用原图")
    ap.add_argument("--manual-corners", action="store_true",
                    help="手动点击凝胶四角（隐含 --rectify）")
    ap.add_argument("--flip", action="store_true",
                    help="水平翻转图像（默认不翻转）")
    ap.add_argument("--demo", action="store_true",
                    help="无交互，用预设示例生成一张标注图")
    ap.add_argument("--mm-per-px", type=float, default=None,
                    help="覆盖自动估算的比例（mm/像素）；未启用 --rectify "
                         "时给出此值才会用 mm 为单位")
    ap.add_argument("--no-crop", action="store_true",
                    help="（兼容旧参数）等同于默认行为：不自动提取凝胶区域")
    ap.add_argument("--no-flip", action="store_true",
                    help="（兼容旧参数）不水平翻转；现在本来就是默认行为")
    ap.add_argument("--marker-kda", default=None,
                    help="Marker 分子量，按从上到下用逗号分隔；"
                         "单位由 --mw-unit 决定（kDa 或 bp）")
    ap.add_argument("--mw-unit", choices=("kDa", "bp"), default=None,
                    help="Marker 分子量单位：kDa（蛋白，默认）或 bp（核酸）")
    ap.add_argument("--from-csv", default=None,
                    help="从已有的 *_lane_measurements.csv 还原并重绘，"
                         "默认不再交互（通常配合 --marker-kda）")
    ap.add_argument("--edit", action="store_true",
                    help="配合 --from-csv：载入已有标注后打开交互窗口，"
                         "可继续手动补充（例如按 t 标指示剂前沿），q 保存")
    ap.add_argument("--dye-front-px", type=float, default=None,
                    help="指示剂前沿（dye front）的 y 像素坐标，"
                         "给已有结果补线时最直接")
    ap.add_argument("--dye-front-mm", type=float, default=None,
                    help="指示剂前沿距加样参考线的距离（mm，向下为正；"
                         "无 mm/px 标定时为 px）；交互模式下在参考线确定后生效")
    ap.add_argument("--crop-rect", default=None,
                    help="配合 --from-csv：手动指定旧结果的裁剪区域 "
                         "x0,y0,x1,y1（相对凝胶图的像素坐标）")
    ap.add_argument("--paper-style", action="store_true",
                    help="以论文展示样式输出：隐藏测量框/距离/参考线/比例尺，"
                         "保留条带名称与 Marker 标尺")
    args = ap.parse_args()
    init_opts = PAPER_OPTIONS if args.paper_style else None

    if args.from_csv:
        crop_override = None
        if args.crop_rect:
            try:
                vals = [float(v) for v in
                        args.crop_rect.replace("，", ",").split(",")]
            except ValueError:
                vals = []
            if len(vals) != 4:
                sys.exit("--crop-rect 格式应为 x0,y0,x1,y1（像素坐标）")
            crop_override = tuple(int(round(v)) for v in vals)
        model, c, prefix = load_from_csv(args.from_csv,
                                         crop_override=crop_override)
        if args.out_prefix:
            prefix = args.out_prefix
        if args.mw_unit:
            model.mw_unit = args.mw_unit
        if args.marker_kda:
            apply_kda_values(model, args.marker_kda)
        elif any(model.marker_kda.values()):
            print("沿用 CSV 中已有的 Marker 分子量。")
        if args.dye_front_px is not None:
            model.dye_front = float(args.dye_front_px)
        elif args.dye_front_mm is not None:
            model.dye_front = model.ref_y + args.dye_front_mm / model.scale
        if args.edit:
            # 打开交互窗口，所有已有泳道 / 条带 / 分子量都保留，
            # 用户可直接按 t 手动补画指示剂前沿。
            print("进入编辑模式：按 t 标注指示剂前沿，q 保存退出。")
            MarkerUI(c, model, prefix, args.from_csv, resume=True,
                     opts=init_opts)
            return
        save_outputs(c, model, prefix, opts=init_opts)
        return

    if args.edit:
        sys.exit("--edit 需要配合 --from-csv 使用："
                 "例如 --from-csv 4-8_Merge_lane_measurements.csv --edit")

    if args.demo and not args.src:
        args.src = os.path.join(BASE, "4-8_Merge.tif")
    src = args.src
    if not src:
        src = choose_image()
        if not src:
            sys.exit("未选择图片，已退出。")
    src = os.path.abspath(src)
    if not os.path.isfile(src):
        sys.exit("文件不存在: %s" % src)

    print("输入图片: %s" % src)
    prefix = args.out_prefix or os.path.splitext(os.path.basename(src))[0]
    print("输出前缀: %s" % prefix)

    gray, color = read_image(src)

    # 默认直接使用原图；只有显式 --rectify（或 --manual-corners）才提取凝胶
    do_rectify = (args.rectify or args.manual_corners) and not args.no_crop
    do_flip = args.flip and not args.no_flip

    if do_rectify:
        if args.manual_corners:
            src_pts = pick_corners(gray)
            auto = False
        else:
            src_pts, auto = detect_corners(gray)
        print("凝胶四角（TL, TR, BR, BL）:\n", np.round(src_pts, 1))
        print("自动检测:", "成功" if auto else "失败，使用经验四角")

        g, c, H, avg_h = rectify(gray, color, src_pts, flip=do_flip)
        scale = (args.mm_per_px if args.mm_per_px
                 else compute_mm_per_px(avg_h, H, gray.shape[0]))
        unit = "mm"
        print("已自动提取凝胶区域%s" % ("并水平翻转" if do_flip else ""))
    else:
        g, c = gray, color
        if do_flip:
            c = np.ascontiguousarray(c[:, ::-1])
            g = np.ascontiguousarray(g[:, ::-1])
        if args.mm_per_px:
            scale = args.mm_per_px
            unit = "mm"
        else:
            scale = 1.0
            unit = "px"
        print("直接使用原图 %dx%d（未自动提取%s）；单位 %s"
              % (c.shape[1], c.shape[0],
                 "，已水平翻转" if do_flip else "", unit))

    suffix = "_gel_flipped.png" if do_flip else "_gel.png"
    rect_path = os.path.join(BASE, prefix + suffix)
    ok, buf = cv2.imencode(".png", c)
    if not ok:
        sys.exit("保存失败: %s" % rect_path)
    buf.tofile(rect_path)
    print("供后续 --from-csv 还原用的图片: %s" % rect_path)
    print("输出尺寸: %dx%d, 比例: %.5f %s/px"
          % (c.shape[1], c.shape[0], scale, unit))

    if args.demo:
        run_demo(c, scale, unit, prefix, opts=init_opts,
                 mw_unit=args.mw_unit or "kDa")
        return

    model = GelModel(c.shape[1], scale, unit)
    model.mw_unit = args.mw_unit or "kDa"
    MarkerUI(c, model, prefix, src, kda_arg=args.marker_kda,
             dye_front_px=args.dye_front_px,
             dye_front_mm=args.dye_front_mm,
             opts=init_opts)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        traceback.print_exc()
        # 打包成窗口程序后没有控制台，至少弹窗告诉用户出了什么事。
        try:
            import tkinter.messagebox as mb
            mb.showerror("凝胶标注", traceback.format_exc())
        except Exception:
            pass
