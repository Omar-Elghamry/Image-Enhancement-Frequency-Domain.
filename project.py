# Project 6: Image Enhancement in the Frequency Domain
# المكتبات: numpy للحسابات - Pillow للصور - tkinter للواجهة

import os
import time
import tkinter as tk
from tkinter import filedialog, messagebox

import numpy as np
from PIL import Image, ImageTk, ImageDraw

FOLDER = os.path.dirname(os.path.abspath(__file__))


# ============================================================
# الجزء الأول: الفلاتر (الحسابات بس - من غير واجهة)
# ============================================================

def distance_map(shape):
    """لكل نقطة في الـ spectrum بنحسب بعدها عن النص (اسمه D)"""
    rows, cols = shape
    u = np.arange(rows) - rows // 2
    v = np.arange(cols) - cols // 2
    V, U = np.meshgrid(v, u)
    return np.sqrt(U ** 2 + V ** 2)


def gaussian_low(shape, d0):
    """Gaussian Low-Pass:  H = e^( -D^2 / (2 * D0^2) )"""
    D = distance_map(shape)
    return np.exp(-(D ** 2) / (2 * d0 ** 2))


def make_filter(name, shape, d0):
    """بيرجع الفلتر H حسب الاسم"""
    if name == "Low-Pass":                       # بيمرر الترددات الواطية => Blur
        return gaussian_low(shape, d0)
    if name == "High-Pass":                      # عكس اللو باس => حواف
        return 1 - gaussian_low(shape, d0)
    if name == "Band-Pass":                      # اللي بين D0 و 2*D0
        return gaussian_low(shape, 2 * d0) - gaussian_low(shape, d0)
    if name == "Homomorphic":                    # بيقلل الإضاءة ويزود التفاصيل
        D = distance_map(shape)
        gamma_low, gamma_high = 0.5, 2.0
        return (gamma_high - gamma_low) * (1 - np.exp(-(D ** 2) / (d0 ** 2))) + gamma_low


def apply_filter(img, H):
    """الخطوات الأساسية في الـ Frequency Domain"""
    F = np.fft.fft2(img)            # 1) الصورة => frequency
    F = np.fft.fftshift(F)          # 2) نجيب التردد الصفر في النص
    G = F * H                       # 3) نضرب في الفلتر
    G = np.fft.ifftshift(G)         # 4) نرجع الترتيب
    result = np.fft.ifft2(G)        # 5) نرجع للصورة (inverse FFT)
    return np.real(result)


def stretch(x):
    """بيمط القيم على 0..255 عشان نقدر نشوف النتيجة"""
    low = np.percentile(x, 1)
    high = np.percentile(x, 99.5)
    x = (x - low) / (high - low) * 255
    return np.clip(x, 0, 255).astype(np.uint8)


def run_filter_math(name, img, d0):
    """بيطبق الفلتر ويرجع (الصورة الناتجة, الفلتر H)"""
    H = make_filter(name, img.shape, d0)

    if name == "Homomorphic":
        log_img = np.log1p(img)                   # log
        filtered = apply_filter(log_img, H)       # فلتر
        result = np.expm1(filtered)               # exp (عكس اللوج)
        return stretch(result), H

    result = apply_filter(img, H)
    if name == "Low-Pass":
        return np.clip(result, 0, 255).astype(np.uint8), H
    return stretch(result), H                     # High و Band فيهم قيم سالبة فنمطها


def histogram_equalization(img):
    """Histogram Equalization (في الـ Spatial Domain - من غير FFT)"""
    hist = np.bincount(img.ravel(), minlength=256)   # عدد البيكسلات لكل درجة رمادي
    cdf = hist.cumsum()                              # المجموع التراكمي
    cdf_min = cdf[cdf > 0][0]
    table = (cdf - cdf_min) / (img.size - cdf_min) * 255
    table = np.clip(np.round(table), 0, 255).astype(np.uint8)
    return table[img]                                # نبدل كل قيمة بالقيمة الجديدة


def spatial_average(img):
    """فلتر Average 5x5 في الـ Spatial Domain (للمقارنة)"""
    img = img.astype(float)
    total = np.zeros_like(img)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            total += np.roll(np.roll(img, dy, axis=0), dx, axis=1)
    return (total / 25).astype(np.uint8)


def add_noise(img):
    """بيضيف Gaussian noise"""
    noise = np.random.normal(0, 20, img.shape)
    return np.clip(img + noise, 0, 255).astype(np.uint8)


def psnr(a, b):
    """مقياس الجودة: كل ما زاد كل ما الصورة أقرب للأصل"""
    mse = np.mean((a.astype(float) - b.astype(float)) ** 2)
    if mse == 0:
        return 99.0
    return 10 * np.log10(255 ** 2 / mse)


def spectrum_image(img):
    """صورة الـ Spectrum:  log(1 + |F|)"""
    F = np.fft.fftshift(np.fft.fft2(img.astype(float)))
    return stretch(np.log1p(np.abs(F)))


def histogram_image(original, result):
    """رسمة Histogram: الأصلية فوق (أزرق) والنتيجة تحت (أحمر)"""
    pic = Image.new("RGB", (256, 250), "white")
    draw = ImageDraw.Draw(pic)
    for img, color, bottom in [(original, "#46598c", 120), (result, "#c83c3c", 245)]:
        hist = np.bincount(img.ravel(), minlength=256)
        heights = hist / hist.max() * 110
        for x in range(256):
            draw.line([(x, bottom), (x, bottom - heights[x])], fill=color)
    return np.array(pic)


def load_image(path):
    """بيقرأ الصورة رمادي (grayscale) ويصغرها لو كبيرة"""
    pic = Image.open(path).convert("L")
    pic.thumbnail((400, 400))
    return np.array(pic)


# ============================================================
# الجزء التاني: الواجهة
# ============================================================

DARK = "#1f3a5f"
LIGHT = "#eef2f7"
BLUE = "#2d6cdf"
GREEN = "#2e9e6b"
ORANGE = "#e08a1e"
GRAY = "#6b7a90"
SIZE = 260                      # حجم كل مربع صورة

root = tk.Tk()
root.title("Image Enhancement in the Frequency Domain")
root.geometry("1100x740")

clean = None                    # الصورة الأصلية
current = None                  # الصورة الحالية (ممكن عليها ضوضاء)
result = None                   # آخر نتيجة
last_name = None                # آخر فلتر اشتغل (للـ slider)


def show(array, label, size=SIZE):
    """بيعرض صورة جوه Label"""
    if array is None:
        array = np.full((size, size), 235, dtype=np.uint8)      # مربع رمادي فاضي
    pic = Image.fromarray(array)
    pic.thumbnail((size, size))
    photo = ImageTk.PhotoImage(pic)
    label.config(image=photo)
    label.image = photo                                         # لازم نحتفظ بيها


def clear_results():
    global result, last_name
    result = None
    last_name = None
    for label in (mask_label, result_label, result_spec_label, hist_label):
        show(None, label)
    status.config(text="Choose a filter from the left panel.")


def set_image(img):
    global clean, current
    clean = img
    current = img
    show(current, original_label)
    show(spectrum_image(current), spec_label)
    clear_results()


# ---------- أزرار الصورة ----------
def open_image():
    path = filedialog.askopenfilename(initialdir=FOLDER,
                                      filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp *.tif")])
    if path:
        set_image(load_image(path))


def noise_clicked():
    global current
    current = add_noise(clean)
    show(current, original_label)
    show(spectrum_image(current), spec_label)
    clear_results()


def reset_clicked():
    set_image(clean)


def save_result():
    if result is None:
        messagebox.showinfo("Save", "Apply a filter first.")
        return
    path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png")])
    if path:
        Image.fromarray(result).save(path)
        status.config(text="Saved: " + path)


# ---------- تشغيل الفلتر ----------
def run_filter(name):
    global result, last_name
    last_name = name
    d0 = slider.get()

    start = time.time()
    if name == "Histogram Equalization":
        result = histogram_equalization(current)
        H = None
    else:
        result, H = run_filter_math(name, current.astype(float), d0)
    seconds = time.time() - start

    show(result, result_label)
    show(spectrum_image(result), result_spec_label)
    show(histogram_image(current, result), hist_label)
    if H is None:
        show(None, mask_label)                       # الـ HE مالوش فلتر H
    else:
        show((H / H.max() * 255).astype(np.uint8), mask_label)

    status.config(text="%s   |   D0 = %d   |   Time = %.3f sec" % (name, d0, seconds))


def slider_moved(value):
    """لما نحرك الـ slider الفلتر بيتعاد على طول"""
    if last_name is not None and last_name != "Histogram Equalization":
        run_filter(last_name)


# ---------- مقارنة Spatial و Frequency ----------
def compare():
    d0 = slider.get()

    t = time.time()
    spatial = spatial_average(current)
    t_spatial = time.time() - t

    t = time.time()
    freq, _ = run_filter_math("Low-Pass", current.astype(float), d0)
    t_freq = time.time() - t

    window = tk.Toplevel(root)
    window.title("Spatial vs Frequency")
    window.config(bg="white")

    items = [
        ("Input", current, "PSNR = %.2f dB" % psnr(clean, current)),
        ("Spatial: Average 5x5", spatial, "PSNR = %.2f dB  |  %.4f sec" % (psnr(clean, spatial), t_spatial)),
        ("Frequency: Gaussian Low-Pass", freq, "PSNR = %.2f dB  |  %.4f sec" % (psnr(clean, freq), t_freq)),
    ]
    for column, (title, array, text) in enumerate(items):
        box = tk.LabelFrame(window, text=title, font=("Segoe UI", 10, "bold"), bg="white")
        box.grid(row=0, column=column, padx=8, pady=8)
        picture = tk.Label(box, bg="white")
        picture.pack(padx=5, pady=5)
        show(array, picture, 330)
        tk.Label(box, text=text, bg="white").pack(pady=(0, 5))

    tk.Label(window, text="PSNR is measured against the clean original (higher = better).",
             bg="white", fg=GRAY).grid(row=1, column=0, columnspan=3, pady=(0, 8))


# ---------- الهيدر والشريط الجانبي ----------
header = tk.Frame(root, bg=DARK)
header.pack(fill="x")
tk.Label(header, text="Image Enhancement in the Frequency Domain", bg=DARK, fg="white",
         font=("Segoe UI", 16, "bold")).pack(side="left", padx=15, pady=10)

status = tk.Label(root, text="", relief="sunken", anchor="w", font=("Segoe UI", 9))
status.pack(fill="x", side="bottom")

body = tk.Frame(root)
body.pack(fill="both", expand=True)

sidebar = tk.Frame(body, bg=LIGHT, width=230)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)


def section(text):
    tk.Label(sidebar, text=text, bg=LIGHT, fg=DARK,
             font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=15, pady=(14, 2))


def button(text, command, color=BLUE):
    tk.Button(sidebar, text=text, command=command, bg=color, fg="white", relief="flat",
              font=("Segoe UI", 10, "bold"), pady=5).pack(fill="x", padx=15, pady=3)


section("1. IMAGE")
button("Open Image", open_image, GRAY)
button("Add Noise", noise_clicked, GRAY)
button("Reset", reset_clicked, GRAY)

section("2. FREQUENCY FILTERS")
button("Low-Pass", lambda: run_filter("Low-Pass"))
button("High-Pass", lambda: run_filter("High-Pass"))
button("Band-Pass", lambda: run_filter("Band-Pass"))

section("3. ENHANCEMENT")
button("Homomorphic Filter", lambda: run_filter("Homomorphic"), GREEN)
button("Histogram Equalization", lambda: run_filter("Histogram Equalization"), GREEN)

section("4. CUTOFF D0")
slider = tk.Scale(sidebar, from_=5, to=100, orient="horizontal", bg=LIGHT,
                  highlightthickness=0, command=slider_moved)
slider.set(30)
slider.pack(fill="x", padx=15)

section("5. COMPARE / SAVE")
button("Spatial vs Frequency", compare, ORANGE)
button("Save Result", save_result, GRAY)


# ---------- مكان الصور (6 مربعات) ----------
main = tk.Frame(body)
main.pack(side="left", fill="both", expand=True, padx=8, pady=4)


def panel(title, row, column):
    box = tk.LabelFrame(main, text=title, font=("Segoe UI", 10, "bold"))
    box.grid(row=row, column=column, padx=6, pady=4, sticky="n")
    label = tk.Label(box)
    label.pack(padx=4, pady=4)
    return label


original_label = panel("Input Image", 0, 0)
spec_label = panel("Input Spectrum", 0, 1)
mask_label = panel("Filter H(u,v)", 0, 2)
result_label = panel("Result", 1, 0)
result_spec_label = panel("Result Spectrum", 1, 1)
hist_label = panel("Histogram: Input (top) / Result (bottom)", 1, 2)


# ---------- أول ما البرنامج يشتغل ----------
path = os.path.join(FOLDER, "camera.png")
if os.path.exists(path):
    set_image(load_image(path))
else:
    messagebox.showinfo("Image", "camera.png not found. Please choose an image.")
    open_image()
    if clean is None:
        root.destroy()
        raise SystemExit

root.mainloop()
