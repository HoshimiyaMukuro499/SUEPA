# -*- coding: utf-8 -*-
"""SUEPA advanced grayscale quantification (GelPy-style engine).

This module is UI-independent.  It takes the SUEPA lane/band model plus the
image and produces per-band integral/fitted areas, RI values and exports.

Models
------
- 面积积分（谷-谷）: local-background-corrected integral inside the band box
- Gaussian, EMG, 平顶(super-Gaussian), Pseudo-Voigt: nonlinear peak fits
  (requires scipy; falls back to the integral if scipy is unavailable)

The 1202 workflow is the reference: full lane width, local linear background
outside the band box, box integral = RI-A, Gaussian fit = RI-B,
RI = target band / (sum of all bands in that lane).
"""
import csv
import json
import math
import os

import cv2
import numpy as np

try:
    from scipy.optimize import curve_fit
    from scipy.special import erfc, erfcx, gamma as _gamma
    HAS_SCIPY = True
except Exception:                                    # pragma: no cover
    curve_fit = None
    erfc = None
    erfcx = None
    _gamma = None
    HAS_SCIPY = False

try:
    from PIL import Image, ImageDraw, ImageFont
    HAS_PIL = True
except Exception:                                    # pragma: no cover
    Image = ImageDraw = ImageFont = None
    HAS_PIL = False

MODELS = ("面积积分（谷-谷）", "Gaussian", "EMG", "平顶（super-Gaussian）",
          "Pseudo-Voigt")
BACKGROUNDS = ("条带外中位数", "局部线性", "滚动最小值")
MODEL_KEYS = {
    "面积积分（谷-谷）": "integral",
    "Gaussian": "gaussian",
    "EMG": "emg",
    "平顶（super-Gaussian）": "flat",
    "Pseudo-Voigt": "pvoigt",
}
BG_KEYS = {"条带外中位数": "median", "局部线性": "linear", "滚动最小值": "rolling"}


# ---------------------------------------------------------------------------
# profile / background
# ---------------------------------------------------------------------------
def lane_profile(gray, x0, x1, smooth=5, polarity="dark"):
    """Mean lane intensity (inverted for dark bands), lightly smoothed."""
    H, W = gray.shape[:2]
    x0 = max(0, min(W - 1, int(round(x0))))
    x1 = max(x0 + 1, min(W, int(round(x1))))
    raw = gray[:, x0:x1].astype(np.float32).mean(axis=1)
    sig = raw if polarity == "light" else 255.0 - raw
    if smooth and smooth > 1:
        k = int(smooth)
        pad = k // 2
        sig = np.convolve(np.pad(sig, (pad, k - 1 - pad), mode="edge"),
                          np.ones(k) / k, mode="valid")
    return sig


def background_curve(profile, y0, y1, method, all_boxes, margin=8):
    """Return a per-row background curve for one band box."""
    n = len(profile)
    if method == "median":
        mask = np.ones(n, dtype=bool)
        for a, b in all_boxes:
            mask[max(0, int(a)):min(n, int(b) + 1)] = False
        bg = float(np.median(profile[mask])) if mask.any() else float(np.median(profile))
        return np.full(n, bg, dtype=np.float32)
    if method == "linear":
        i0 = max(0, min(n - 1, int(round(y0))))
        i1 = max(i0, min(n - 1, int(round(y1))))
        margin = max(3, int(margin))
        la, lb = max(0, i0 - margin), max(0, i0 - margin // 2)
        ra, rb = min(n - 1, i1 + margin // 2), min(n, i1 + margin + 1)
        left = profile[la:lb].mean() if lb > la else profile[i0]
        right = profile[ra:rb].mean() if rb > ra else profile[i1]
        return np.interp(np.arange(n), [i0, i1], [left, right]).astype(np.float32)
    if method == "rolling":
        k = 51
        pad = np.pad(profile, (k // 2, k // 2), mode="edge")
        base = np.lib.stride_tricks.sliding_window_view(pad, k).min(axis=1)
        base = np.convolve(np.pad(base, (5, 5), mode="edge"),
                           np.ones(11) / 11, mode="valid")
        return base.astype(np.float32)
    return np.zeros(n, dtype=np.float32)


def box_area(profile, bg, y0, y1):
    i0 = max(0, int(round(y0)))
    i1 = min(len(profile) - 1, int(round(y1)))
    if i1 <= i0:
        return 0.0
    return float(np.maximum(0.0, profile[i0:i1 + 1] - bg[i0:i1 + 1]).sum())


def peak_metrics(profile, bg, y0, y1):
    i0 = max(0, int(round(y0)))
    i1 = min(len(profile) - 1, int(round(y1)))
    seg = profile[i0:i1 + 1] - bg[i0:i1 + 1]
    if seg.size == 0 or seg.max() <= 0:
        return dict(height=0.0, fwhm=0.0, center=0.5 * (y0 + y1))
    pk = int(np.argmax(seg))
    h = float(seg[pk])
    half = h / 2.0
    a = pk
    while a > 0 and seg[a] > half:
        a -= 1
    b = pk
    while b < len(seg) - 1 and seg[b] > half:
        b += 1
    return dict(height=h, fwhm=float(b - a), center=float(i0 + pk))


# ---------------------------------------------------------------------------
# peak models
# ---------------------------------------------------------------------------
def _gauss(x, A, mu, sig):
    return A * np.exp(-(x - mu) ** 2 / (2 * sig ** 2))


def _emg(x, A, mu, sig, lam):
    # numerically stable form: exp(E)*erfc(z) = exp(-t^2/2sig^2)*erfcx(z)
    t = x - mu
    z = (lam * sig * sig - t) / (np.sqrt(2.0) * sig)
    return (A * (lam / 2.0)
            * np.exp(-t * t / (2.0 * sig * sig))
            * erfcx(z))


def _flat(x, A, mu, w, p):
    return A * np.exp(-np.abs((x - mu) / w) ** p)


def _pvoigt(x, A, mu, sig, eta):
    g = np.exp(-(x - mu) ** 2 / (2 * sig ** 2))
    l = 1.0 / (1.0 + ((x - mu) / sig) ** 2)
    return A * ((1 - eta) * g + eta * l)


def _fit_r2(y, yhat):
    ss = float(((y - yhat) ** 2).sum())
    st = float(((y - y.mean()) ** 2).sum())
    return 1.0 - ss / st if st > 0 else float("nan")


def fit_band(profile, bg, y0, y1, model, pad=6):
    """Fit one band.  Returns dict(area, model, r2, height, sigma, ok)."""
    i0 = max(0, int(round(y0)) - int(pad))
    i1 = min(len(profile) - 1, int(round(y1)) + int(pad))
    x = np.arange(i0, i1 + 1, dtype=float)
    y = profile[i0:i1 + 1] - bg[i0:i1 + 1]
    integral = box_area(profile, bg, y0, y1)
    if model == "integral" or not HAS_SCIPY or y.size < 8 or y.max() <= 1:
        return dict(area=integral, model=model, r2=float("nan"),
                    height=float(max(0.0, y.max())), sigma=float("nan"),
                    ok=(model == "integral"))
    x0 = float(x[int(np.argmax(y))])
    A0 = float(max(y.max(), 1.0))
    w0 = max(2.0, (float(y1) - float(y0)) / 2.355)
    hi = max(y1, y0 + 2)
    try:
        if model == "gaussian":
            popt, _ = curve_fit(
                _gauss, x, y, p0=[A0, x0, w0],
                bounds=([0, y0 - pad, 0.8], [A0 * 4, hi + pad, max(8, 4 * w0)]),
                maxfev=40000)
            area = float(abs(popt[0]) * abs(popt[2]) * math.sqrt(2 * math.pi))
            sigma = float(abs(popt[2]))
            yhat = _gauss(x, *popt)
        elif model == "emg":
            best = None
            for lam0 in (0.02, 0.1, 0.5, 2.0, 6.0):
                for s0 in (w0, max(2.0, w0 / 2), w0 * 1.5):
                    try:
                        p, _ = curve_fit(
                            _emg, x, y, p0=[A0, x0, s0, lam0],
                            bounds=([0, y0 - pad, 0.8, 0.001],
                                    [A0 * 10, hi + pad, max(10, 4 * w0), 20.0]),
                            maxfev=60000)
                        yh = _emg(x, *p)
                        r2 = _fit_r2(y, yh)
                        if best is None or r2 > best[0]:
                            best = (r2, p, yh)
                    except Exception:
                        pass
            if best is None:
                raise RuntimeError("EMG fit failed")
            _, popt, yhat = best
            area = float(abs(popt[0]))
            sigma = float(abs(popt[2]))
        elif model == "flat":
            popt, _ = curve_fit(
                _flat, x, y, p0=[A0, x0, w0, 2.5],
                bounds=([0, y0 - pad, 0.8, 1.2],
                        [A0 * 4, hi + pad, max(10, 4 * w0), 8.0]),
                maxfev=40000)
            p = float(popt[3])
            area = float(2 * abs(popt[0]) * abs(popt[2]) * _gamma(1 + 1 / p))
            sigma = float(abs(popt[2]))
            yhat = _flat(x, *popt)
        elif model == "pvoigt":
            popt, _ = curve_fit(
                _pvoigt, x, y, p0=[A0, x0, w0, 0.5],
                bounds=([0, y0 - pad, 0.8, 0.0],
                        [A0 * 4, hi + pad, max(10, 4 * w0), 1.0]),
                maxfev=40000)
            trapz = getattr(np, "trapezoid", None) or np.trapz
            area = float(trapz(np.maximum(0.0, _pvoigt(x, *popt)), x))
            sigma = float(abs(popt[2]))
            yhat = _pvoigt(x, *popt)
        else:
            return dict(area=integral, model=model, r2=float("nan"),
                        height=float(max(0.0, y.max())), sigma=float("nan"),
                        ok=False)
        r2 = _fit_r2(y, yhat)
        if r2 <= 0.8:
            return dict(area=integral, model=model + " (fallback)", r2=r2,
                        height=float(abs(popt[0])), sigma=sigma, ok=False)
        return dict(area=area, model=model, r2=r2,
                    height=float(abs(popt[0])), sigma=sigma, ok=True)
    except Exception:
        return dict(area=integral, model=model, r2=float("nan"),
                    height=float(max(0.0, y.max())), sigma=float("nan"),
                    ok=False)


# ---------------------------------------------------------------------------
# main analysis
# ---------------------------------------------------------------------------
def _merge_boxes(bands, gap):
    """Merge adjacent band boxes whose gap is <= gap px."""
    if gap <= 0 or not bands:
        return bands
    out = [dict(bands[0])]
    for b in bands[1:]:
        if float(b["top"]) - float(out[-1]["bottom"]) <= gap:
            out[-1]["bottom"] = max(float(out[-1]["bottom"]), float(b["bottom"]))
        else:
            out.append(dict(b))
    return out


def analyze(rgb_bgr, lanes, model_name="Gaussian", bg_name="局部线性",
            target_uid=None, smooth=5, roi_trim=0.0, bg_margin=8,
            fit_pad=6, sat_threshold=20.0, polarity="dark",
            ri_denominator="all", merge_gap=0.0, fixed_window=None):
    """Run the advanced analysis.

    lanes: [{'label','left','right','marker','bands':[{'top','bottom','uid'}]}]
    extra controls: lane-width trim, smoothing, background margin, fit padding,
    saturation threshold, band polarity, RI denominator, band merging and an
    optional fixed y-window for the target band.
    Returns (rows, meta, profiles).
    """
    gray = cv2.cvtColor(rgb_bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    model = MODEL_KEYS.get(model_name, "gaussian")
    bg_method = BG_KEYS.get(bg_name, "linear")
    rows = []
    profiles = {}
    for lane in lanes:
        if lane.get("marker"):
            continue
        bands = sorted(lane.get("bands", []), key=lambda b: b["top"])
        if not bands:
            continue
        bands = _merge_boxes(bands, float(merge_gap))
        if fixed_window:
            ftop, fbot = float(fixed_window[0]), float(fixed_window[1])
            bands[0] = dict(bands[0], top=ftop, bottom=fbot)
        w = max(1.0, float(lane["right"]) - float(lane["left"]))
        left = float(lane["left"]) + float(roi_trim) * w
        right = float(lane["right"]) - float(roi_trim) * w
        prof = lane_profile(gray, left, right, smooth, polarity)
        profiles[lane["label"]] = prof
        boxes = [(b["top"], b["bottom"]) for b in bands]
        band_rows = []
        for k, b in enumerate(bands):
            y0, y1 = float(b["top"]), float(b["bottom"])
            bg = background_curve(prof, y0, y1, bg_method, boxes, bg_margin)
            area = box_area(prof, bg, y0, y1)
            pm = peak_metrics(prof, bg, y0, y1)
            fit = fit_band(prof, bg, y0, y1, model, fit_pad)
            x0 = max(0, int(round(left)))
            x1 = min(gray.shape[1], int(round(right)))
            roi = (gray[max(0, int(y0)):min(gray.shape[0], int(y1) + 1),
                       x0:x1] if x1 > x0 else None)
            if roi is not None and roi.size:
                if polarity == "light":
                    sat_gray = float(roi.max())
                    saturated = sat_gray >= 255.0 - float(sat_threshold)
                else:
                    sat_gray = float(roi.min())
                    saturated = sat_gray <= float(sat_threshold)
            else:
                sat_gray = float("nan")
                saturated = False
            band_rows.append(dict(
                lane=lane["label"], lane_index=lane.get("index", -1),
                band=k + 1, uid=b.get("uid"),
                top=y0, bottom=y1, width=y1 - y0,
                center=pm["center"], peak_height=pm["height"],
                fwhm=pm["fwhm"], area=area,
                fit_area=fit["area"], fit_model=fit["model"],
                fit_r2=fit["r2"], fit_ok=fit["ok"],
                min_gray=sat_gray, saturated=saturated,
                bg=float(np.median(bg)),
            ))
        target = None
        if fixed_window:
            target = band_rows[0]
        elif target_uid is not None:
            target = next((r for r in band_rows if r["uid"] == target_uid), None)
        if target is None:
            target = min(band_rows, key=lambda r: r["top"])

        if ri_denominator == "profile":
            bg_all = background_curve(prof, 0, len(prof) - 1, "median", boxes)
            total_i = float(np.maximum(0.0, prof - bg_all).sum())
            total_f = total_i
        elif ri_denominator == "target_lower":
            included = [target] + [r for r in band_rows
                                   if r is not target
                                   and r["top"] >= target["bottom"] - 0.5]
            total_i = sum(r["area"] for r in included)
            total_f = sum(r["fit_area"] for r in included)
        else:
            total_i = sum(r["area"] for r in band_rows)
            total_f = sum(r["fit_area"] for r in band_rows)

        for r in band_rows:
            r["is_target"] = (r is target)
            r["total_area"] = total_i
            r["total_fit_area"] = total_f
            r["RI"] = (r["area"] / total_i) if total_i > 0 else 0.0
            r["RI_fit"] = (r["fit_area"] / total_f) if total_f > 0 else 0.0
            r["target_RI"] = (target["area"] / total_i) if total_i > 0 else 0.0
            r["target_RI_fit"] = (target["fit_area"] / total_f) if total_f > 0 else 0.0
            rows.append(r)
    meta = dict(model=model_name, model_key=model, background=bg_name,
                bg_key=bg_method, roi_trim=roi_trim, smooth=smooth,
                bg_margin=bg_margin, fit_pad=fit_pad,
                sat_threshold=sat_threshold, polarity=polarity,
                ri_denominator=ri_denominator, merge_gap=merge_gap,
                fixed_window=fixed_window,
                n_lanes=len(profiles), n_bands=len(rows),
                scipy=HAS_SCIPY, version="0.5.1")
    return rows, meta, profiles


# ---------------------------------------------------------------------------
# exports
# ---------------------------------------------------------------------------
FIELDS = ["lane", "lane_index", "band", "top", "bottom", "width", "center",
          "peak_height", "fwhm", "area", "fit_area", "fit_model", "fit_r2",
          "fit_ok", "bg", "min_gray", "saturated", "is_target", "total_area",
          "total_fit_area", "RI", "RI_fit", "target_RI", "target_RI_fit"]


def export_csv(rows, path):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(FIELDS)
        for r in rows:
            w.writerow([("%.4f" % r[k]) if isinstance(r[k], float) else r[k]
                        for k in FIELDS])
    return path


def export_json(rows, meta, path):
    data = dict(meta=meta, rows=[{k: (None if isinstance(r[k], float)
                                     and math.isnan(r[k]) else r[k])
                                  for k in FIELDS} for r in rows])
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return path


def export_xlsx(rows, meta, path):
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill
    except Exception:
        return None
    wb = Workbook()
    ws = wb.active
    ws.title = "bands"
    ws.append(FIELDS)
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="DDEBF7")
    for r in rows:
        ws.append([r[k] for k in FIELDS])
    for i, k in enumerate(FIELDS, 1):
        ws.column_dimensions[chr(64 + i) if i <= 26 else "A"].width = max(
            10, min(22, len(k) + 4))
    meta_ws = wb.create_sheet("meta")
    for k, v in meta.items():
        meta_ws.append([k, v])
    wb.save(path)
    return path


def export_markdown(rows, meta, path):
    lines = ["# SUEPA 进阶灰度分析", ""]
    lines.append("- 模型：%s" % meta.get("model"))
    lines.append("- 背景：%s" % meta.get("background"))
    lines.append("- 泳道宽度：%d%%；平滑：%s；背景锚点：%s px；拟合窗口：%s px"
                 % (round(100 * (1 - 2 * float(meta.get("roi_trim", 0.0)))),
                    meta.get("smooth"), meta.get("bg_margin"),
                    meta.get("fit_pad")))
    lines.append("- 饱和阈值：%s；极性：%s；RI 分母：%s；合并相邻带：%s px；固定 T 窗口：%s"
                 % (meta.get("sat_threshold"), meta.get("polarity"),
                    meta.get("ri_denominator"), meta.get("merge_gap"),
                    meta.get("fixed_window")))
    lines.append("- 泳道数：%s；条带数：%s" % (meta.get("n_lanes"),
                                              meta.get("n_bands")))
    lines.append("")
    lines.append("| 泳道 | 带# | 上 | 下 | 宽 | 峰高 | 积分面积 | 拟合面积 | 模型 | R² | RI | RI(拟合) |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|")
    for r in rows:
        lines.append("| %s | %d | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f | %s | %s | %.3f | %.3f |" % (
            r["lane"], r["band"], r["top"], r["bottom"], r["width"],
            r["peak_height"], r["area"], r["fit_area"], r["fit_model"],
            "—" if math.isnan(r["fit_r2"]) else "%.3f" % r["fit_r2"],
            r["RI"], r["RI_fit"]))
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return path


def _font(size):
    if not HAS_PIL:
        return None
    for p in (r"C:\Windows\Fonts\simhei.ttf", r"C:\Windows\Fonts\msyh.ttc"):
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            pass
    return ImageFont.load_default()


def export_boxes_png(rgb_bgr, lanes, rows, path):
    if not HAS_PIL:
        return None
    img = Image.fromarray(cv2.cvtColor(rgb_bgr, cv2.COLOR_BGR2RGB))
    head = 52
    canvas = Image.new("RGB", (img.width, img.height + head), "white")
    canvas.paste(img, (0, head))
    d = ImageDraw.Draw(canvas)
    tf, lf, sf = _font(14), _font(11), _font(9)
    d.text((8, 6), "SUEPA 进阶灰度分析：条带框", fill=(0, 0, 0), font=tf)
    d.rectangle([430, 8, 442, 19], fill=(255, 140, 0))
    d.text((446, 6), "目标带", fill=(0, 0, 0), font=sf)
    d.rectangle([520, 8, 532, 19], fill=(30, 110, 255))
    d.text((536, 6), "其他条带", fill=(0, 0, 0), font=sf)
    by_lane = {}
    for r in rows:
        by_lane.setdefault(r["lane"], []).append(r)
    lane_map = {l["label"]: l for l in lanes if not l.get("marker")}
    for label, rs in by_lane.items():
        lane = lane_map.get(label)
        if not lane:
            continue
        L, R = int(round(lane["left"])), int(round(lane["right"]))
        d.line([(L, head), (L, head + img.height)], fill=(220, 0, 0), width=1)
        d.line([(R, head), (R, head + img.height)], fill=(220, 0, 0), width=1)
        d.text(((L + R) / 2 - 9, 30), label, fill=(0, 0, 0), font=lf)
        for r in rs:
            col = (255, 140, 0) if r["is_target"] else (30, 110, 255)
            d.rectangle([L + 1, head + r["top"], R - 1, head + r["bottom"]],
                        outline=col, width=2)
    canvas.save(path)
    return path


def export_profiles_png(profiles, rows, path, max_cols=4):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    from matplotlib.patches import Patch
    for _fp in (r"C:\Windows\Fonts\simhei.ttf", r"C:\Windows\Fonts\msyh.ttc"):
        try:
            font_manager.fontManager.addfont(_fp)
            break
        except Exception:
            pass
    plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
    n = len(profiles)
    if n == 0:
        return None
    cols = min(max_cols, n)
    rows_n = int(math.ceil(n / cols))
    fig, axes = plt.subplots(rows_n, cols, figsize=(3.2 * cols, 2.8 * rows_n),
                             squeeze=False)
    by_lane = {}
    for r in rows:
        by_lane.setdefault(r["lane"], []).append(r)
    for ax, (label, prof) in zip(axes.ravel(), profiles.items()):
        lane_rows = by_lane.get(label, [])
        ax.plot(prof, np.arange(len(prof)), color="#222222", lw=1.0)
        for r in lane_rows:
            col = "#f5b041" if r["is_target"] else "#4a90d9"
            ax.axhspan(r["top"], r["bottom"], color=col, alpha=0.28, lw=0)
        ax.set_ylim(len(prof), 0)
        ri = lane_rows[0]["target_RI"] if lane_rows else 0.0
        ri_f = lane_rows[0]["target_RI_fit"] if lane_rows else 0.0
        ax.set_title("%s  RI=%.3f / %.3f" % (label, ri, ri_f), fontsize=8)
        ax.tick_params(labelsize=7)
        ax.grid(alpha=0.2, lw=0.4)
    for ax in axes.ravel()[n:]:
        ax.axis("off")
    handles = [Patch(facecolor="#f5b041", alpha=0.5, label="目标带"),
               Patch(facecolor="#4a90d9", alpha=0.4, label="其他条带")]
    axes[0, 0].legend(handles=handles, fontsize=7, loc="upper right")
    fig.suptitle("SUEPA 进阶灰度分析：lane profile", fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)
    return path


def export_all(rows, meta, rgb_bgr, lanes, profiles, outdir, prefix,
               formats):
    """Write the selected formats; returns {format: path}."""
    os.makedirs(outdir, exist_ok=True)
    base = os.path.join(outdir, prefix + "_advanced")
    out = {}
    if "csv" in formats:
        out["csv"] = export_csv(rows, base + ".csv")
    if "json" in formats:
        out["json"] = export_json(rows, meta, base + ".json")
    if "xlsx" in formats:
        p = export_xlsx(rows, meta, base + ".xlsx")
        if p:
            out["xlsx"] = p
    if "md" in formats:
        out["md"] = export_markdown(rows, meta, base + "_report.md")
    if "boxes" in formats:
        p = export_boxes_png(rgb_bgr, lanes, rows, base + "_boxes.png")
        if p:
            out["boxes"] = p
    if "profiles" in formats:
        p = export_profiles_png(profiles, rows, base + "_profiles.png")
        if p:
            out["profiles"] = p
    return out
