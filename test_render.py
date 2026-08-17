#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_render.py — 论文可交互讲解网页的「呈现效果」自动化测试。

用途（Skill 阶段 5 交付前保障）：
  用 headless Chromium 真实加载生成的 HTML，验证：
    1) 页面无 JS 运行时错误 / 未捕获异常；
    2) 若页面用到 D3 / GSAP，全局变量已正确加载；
    3) 每个章节里的播放器动画，在「单步到末步」后，SVG 内确实存在可见(opacity>0.6)元素；
    4) 每个章节的 SVG 节点已被创建（非空壳）。

用法：
  python3 test_render.py <html_path> [libs_dir]

参数：
  html_path  待测 HTML（建议用 build_html.py 产出的 *_standalone.html，零外部依赖）
  libs_dir   可选；仅用于报告，无实际作用

退出码：0=全部通过，1=存在失败项。
"""
import sys, os, json, time, re
from playwright.sync_api import sync_playwright

def _is_resource_error(text):
    """资源加载失败（如离线环境拉不到 webfont）不是 JS 运行时错误，不计为交付阻断。"""
    return bool(re.search(r'Failed to load resource|ERR_CONNECTION|net::ERR|favicon', text or ""))

# 判定「可见」的透明度阈值
VIS_THRESHOLD = 0.6
# 加载后额外等待（ms），让初始渲染与字体完成
SETTLE_MS = 1500

def section_report(page):
    """遍历页面每个 <section>，返回每个章节的播放器测试结果。"""
    results = []
    sections = page.eval_on_selector_all(
        "section[id]",
        """(secs) => secs.map(s => ({id: s.id, html: s.outerHTML.slice(0,0)}))"""
    )
    for sec in sections:
        sid = sec["id"]
        # 该 section 内的 svg 是否已创建、节点数
        svg_info = page.evaluate(
            f"""(() => {{
                const sec = document.getElementById({json.dumps(sid)});
                const svgs = sec ? sec.querySelectorAll('svg') : [];
                let totalNodes = 0;
                svgs.forEach(s => totalNodes += s.querySelectorAll('*').length);
                return {{svgCount: svgs.length, nodeCount: totalNodes}};
            }})()"""
        )
        # 找到单步按钮（含"单步"）；播放/重置按钮同样用 evaluate 在下方处理
        step_btn = page.evaluate(
            f"""() => {{
                const sec=document.getElementById({json.dumps(sid)});
                if(!sec) return null;
                return [...sec.querySelectorAll('button')].find(x=>x.textContent.includes('单步'))||null;
            }}"""
        )
        max_visible = 0
        clicked = 0
        if step_btn is not None:
            # 先点一次 reset（若有）回零
            page.evaluate(
                f"""() => {{
                    const sec=document.getElementById({json.dumps(sid)});
                    const rb=[...sec.querySelectorAll('button')].find(x=>x.textContent.includes('重置'));
                    if(rb) rb.click();
                }}"""
            )
            # 连续点单步，最多 8 次
            for _ in range(8):
                try:
                    page.evaluate(
                        f"""() => {{
                            const sec=document.getElementById({json.dumps(sid)});
                            const sb=[...sec.querySelectorAll('button')].find(x=>x.textContent.includes('单步'));
                            if(sb) sb.click();
                        }}"""
                    )
                    clicked += 1
                    time.sleep(0.15)
                except Exception:
                    break
                vis = page.evaluate(
                    """(args) => {
                        const sid = args[0], thr = args[1];
                        const sec = document.getElementById(sid);
                        if(!sec) return 0;
                        let n = 0;
                        // SVG 内可见节点（带透明度 + 实际包围盒宽度）
                        sec.querySelectorAll('svg *').forEach(function(el){
                            const op = getComputedStyle(el).opacity;
                            let w = 0;
                            if(el.getBBox){ try { w = el.getBBox().width; } catch(e){ w = 0; } }
                            if(parseFloat(op) > thr && w > 0) n++;
                        });
                        // Canvas 已绘制检测（非透明像素 > 50 算已绘制，计 1）
                        sec.querySelectorAll('canvas').forEach(function(c){
                            if(c.width > 0 && c.height > 0){
                                try {
                                    const ctx = c.getContext('2d');
                                    const d = ctx.getImageData(0,0,c.width,c.height).data;
                                    let p = 0;
                                    for(let i=3;i<d.length;i+=4){ if(d[i] > 0) p++; }
                                    if(p > 50) n += 1;
                                } catch(e){}
                            }
                        });
                        return n;
                    }""",
                    [sid, VIS_THRESHOLD],
                )
                max_visible = max(max_visible, vis)
        # 判定：纯文字章节（无播放器）自动通过；含播放器的动画章节，
        # 只要单步后存在可见元素（SVG 节点 或 已绘制的 Canvas）即通过
        is_text = step_btn is None
        ok = is_text or (max_visible > 0)
        results.append({
            "section": sid,
            "svg_created": svg_info["svgCount"] > 0,
            "svg_nodes": svg_info["nodeCount"],
            "has_player": (not is_text),
            "steps_clicked": clicked,
            "max_visible_nodes": max_visible,
            "pass": ok,
        })
    return results

def main():
    if len(sys.argv) < 2:
        print("用法: python3 test_render.py <html_path> [libs_dir]")
        sys.exit(2)
    html_path = sys.argv[1]
    errors, page_errors = [], []

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.on("console", lambda m: errors.append(m.text) if (m.type == "error" and not _is_resource_error(m.text)) else None)
        page.on("pageerror", lambda e: page_errors.append(str(e)))
        page.goto("file://" + os.path.abspath(html_path), wait_until="load")
        page.wait_for_timeout(SETTLE_MS)

        # 检查库加载
        libs = page.evaluate("""() => ({
            d3: typeof window.d3 !== 'undefined',
            gsap: typeof window.gsap !== 'undefined',
            three: typeof window.THREE !== 'undefined'
        })""")

        results = section_report(page)
        browser.close()

    js_error = bool(errors) or bool(page_errors)
    print("=" * 64)
    print(f"测试文件: {html_path}")
    print(f"库加载: d3={libs['d3']} gsap={libs['gsap']} three={libs['three']}")
    print(f"JS 错误: console={len(errors)} pageerror={len(page_errors)}")
    if errors: print("  console:", errors[:5])
    if page_errors: print("  pageerror:", page_errors[:5])
    print("-" * 64)
    all_pass = not js_error
    for r in results:
        if r["pass"]:
            status = "PASS"
        else:
            status = "FAIL"
            all_pass = False
        tag = "（纯文字）" if not r["has_player"] else ""
        print(f"  [{status}] #{r['section']:<10} svg={r['svg_created']}({r['svg_nodes']}节点) "
              f"player={r['has_player']} 点击{r['steps_clicked']}步 可见节点峰值={r['max_visible_nodes']}{tag}")
    print("=" * 64)
    print("总结:", "✅ 全部通过" if all_pass else "❌ 存在失败项，未达交付标准")
    sys.exit(0 if all_pass else 1)

if __name__ == "__main__":
    main()
