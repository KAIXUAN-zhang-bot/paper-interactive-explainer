#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_html.py — 把论文讲解 HTML 里的外部 CDN 依赖内联，产出「零外部依赖」单文件。

解决的问题（用户实测反馈的根因事故）：
  生成的讲解页若用 <script src="https://cdn.jsdelivr.net/..."> 引用 D3/GSAP/Three/KaTeX，
  在「无法访问外网的预览环境」里会加载失败 → 首个 IIFE 抛 ReferenceError →
  由于所有动画代码在同一 <script> 块内，一处报错导致全部动画"一错全挂" → 全空白。
  把库内联进 HTML，彻底消除网络依赖，保证离线也能完整呈现。

用法：
  python3 build_html.py <html_path> [--libs <dir>] [--out <out_path>]

默认：libs 目录 = 本脚本同级的 libs；输出 = <原名>_standalone.html
"""
import sys, os, re, argparse

# 已知本地库文件名（按下载到 libs/ 的实际文件名匹配）
KNOWN = ["d3.min.js", "gsap.min.js", "three.min.js", "katex.min.js", "auto-render.min.js"]

def find_libs_dir(explicit):
    if explicit:
        return explicit
    here = os.path.dirname(os.path.abspath(__file__))
    for c in [os.path.join(here, "libs"), os.path.join(os.getcwd(), "libs"),
              os.path.join(here, "..", "libs")]:
        if os.path.isdir(c):
            return os.path.abspath(c)
    return os.path.join(os.getcwd(), "libs")

def inline(html, libs_dir):
    replaced = 0
    # ---- 1) 内联 <script src>（容忍 defer / async 等任意属性）----
    for m in re.finditer(r'<script\b[^>]*\ssrc="([^"]+)"[^>]*>\s*</script>', html):
        full = m.group(0)          # 整段标签，含 defer 等属性
        src = m.group(1)
        fname = src.rstrip("/").split("/")[-1]
        path = os.path.join(libs_dir, fname)
        if not os.path.isfile(path):
            # 退而按关键字匹配
            hit = None
            low = src.lower()
            for k, f in (("d3", "d3.min.js"), ("gsap", "gsap.min.js"),
                         ("three", "three.min.js"), ("katex", "katex.min.js")):
                if k in low:
                    hit = f
                    break
            if hit:
                path = os.path.join(libs_dir, hit)
        if not os.path.isfile(path):
            print(f"  ⚠ 缺失本地库: {src}（跳过，保留原 CDN 引用）")
            continue
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            code = f.read()
        code = code.replace("</script>", "<\\/script>")
        html = html.replace(full, f"<script>\n{code}\n</script>", 1)
        replaced += 1
    # ---- 2) 内联 KaTeX CSS + 字体（base64 data URI，真正零网络依赖）----
    for href in re.findall(r'<link[^>]+href="([^"]*katex[^"]*\.css)"[^>]*>', html):
        cpath = os.path.join(libs_dir, "katex.min.css")
        if not os.path.isfile(cpath):
            continue
        with open(cpath, "r", encoding="utf-8", errors="replace") as f:
            css = f.read()
        css = inline_katex_fonts(css, libs_dir)
        html = re.sub(r'<link[^>]+href="' + re.escape(href) + r'"[^>]*>',
                      f"<style>\n{css}\n</style>", html, count=1)
        replaced += 1
    return html, replaced


def inline_katex_fonts(css, libs_dir):
    """把 KaTeX CSS 里的字体 url 内联为 base64 data URI（仅保留 woff2，去掉 woff/ttf），
    使产出文件离线也能正确渲染数学公式，不依赖任何外网。"""
    import base64, urllib.request, ssl
    fonts_dir = os.path.join(libs_dir, "fonts")
    os.makedirs(fonts_dir, exist_ok=True)
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    def repl(m):
        url = m.group(1)                 # 形如 fonts/KaTeX_Main-Regular.woff2
        fname = url.split("/")[-1]
        # 只保留 woff2；woff/ttf 直接丢弃（现代浏览器均支持 woff2）
        if not fname.endswith(".woff2"):
            return "url()"               # 占位，后续整体 @font-face 仍有效（woff2 提供）
        local = os.path.join(fonts_dir, fname)
        if not os.path.isfile(local):
            try:
                remote = "https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/fonts/" + fname
                with urllib.request.urlopen(remote, timeout=20, context=ctx) as r:
                    data = r.read()
                with open(local, "wb") as f:
                    f.write(data)
            except Exception as e:
                print(f"  ⚠ 字体下载失败: {fname} ({e})")
                return "url()"
        with open(local, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
        return f"url(data:font/woff2;base64,{b64})"

    css = re.sub(r'url\(([^)]*fonts/[^)]+)\)', repl, css)
    # 清理因丢弃 woff/ttf 产生的空 url()
    css = re.sub(r'url\(\s*\)\s*,?\s*', "", css)
    css = re.sub(r'src:\s*;', "src:local('KaTeX');", css)  # 兜底
    return css

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("--libs", default=None)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    libs_dir = find_libs_dir(args.libs)
    print(f"libs 目录: {libs_dir}")
    with open(args.html, "r", encoding="utf-8", errors="replace") as f:
        html = f.read()
    html, n = inline(html, libs_dir)
    out = args.out or (os.path.splitext(args.html)[0] + "_standalone.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"内联资源数量: {n}")
    print(f"✅ 已产出零依赖单文件: {out}  ({os.path.getsize(out)//1024} KB)")

if __name__ == "__main__":
    main()
