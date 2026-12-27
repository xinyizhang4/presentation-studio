"""Read-only structural cues for human review. Python 3.9+, standard library."""
import argparse
from collections import Counter
import json
import posixpath
import re
from urllib.parse import unquote
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile


def read_xml(z, path):
    if z.getinfo(path).file_size > 16 * 1024 * 1024:
        raise ValueError("XML 部件过大，改用逐页查看")
    raw = z.read(path)
    if b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper():
        raise ValueError("不支持自定义 XML 实体")
    return ET.fromstring(raw)


def ordered_slides(z):
    doc = read_xml(z, "ppt/presentation.xml")
    size = doc.find("{*}sldSz")
    dims = tuple(int(size.attrib[k]) for k in ("cx", "cy"))
    if min(dims) <= 0:
        raise ValueError("页面尺寸无效")
    rels = read_xml(z, "ppt/_rels/presentation.xml.rels")
    targets = {r.get("Id"): r.attrib["Target"] for r in rels
               if r.get("Type", "").endswith("/slide") and r.get("TargetMode") != "External"}
    for page, entry in enumerate(doc.findall("{*}sldIdLst/{*}sldId"), 1):
        rel_id = next((v for k, v in entry.attrib.items() if k.endswith("}id")), None)
        path = posixpath.normpath(posixpath.join("ppt", unquote(targets[rel_id]))).lstrip("/")
        yield page, read_xml(z, path), dims


def geometry(root, dims):
    """Bin top-level body objects on a 5% grid. Ignore furniture and thin rules."""
    boxes, rows = Counter(), {}
    for shape in root.findall("{*}cSld/{*}spTree/*"):
        kind = shape.tag.split("}")[-1]
        if kind not in ("sp", "pic", "graphicFrame", "grpSp"):
            continue
        ph = shape.find("./*/{*}nvPr/{*}ph")
        if ph is not None and ph.get("type") in ("title", "ctrTitle", "subTitle", "ftr", "dt", "sldNum", "hdr"):
            continue
        tr = shape.find("{*}xfrm")
        if tr is None:
            tr = shape.find("*/{*}xfrm")
        if tr is None:
            continue
        off, ext = tr.find("{*}off"), tr.find("{*}ext")
        if off is None or ext is None:
            continue
        x, y = (int(off.attrib[k]) / d for k, d in zip(("x", "y"), dims))
        w, h = (int(ext.attrib[k]) / d for k, d in zip(("cx", "cy"), dims))
        if w < .035 or h < .035 or y >= .91 or y + h <= .16 or w * h > .9:
            continue
        geom = shape.find("{*}spPr/{*}prstGeom")
        form = geom.get("prst") if geom is not None else kind
        if kind == "graphicFrame":
            form = "table" if shape.find(".//{*}tbl") is not None else "graphic"
        gx, gy, gw, gh = (round(v * 20) for v in (x, y, w, h))
        boxes[(form, gx, gy, gw, gh)] += 1
        if form in ("rect", "roundRect") and w >= .15 and h >= .19:
            rows.setdefault((gy, gw, gh), set()).add(gx)
    repeated = any(len(xs) >= 3 and all(b-a >= width-1 for a, b in zip(sorted(xs), sorted(xs)[1:]))
                   for (_, width, _), xs in rows.items())
    return boxes, repeated


def inspect(path):
    result = {"pages": 0, "hidden": [], "limited_geometry": [], "signals": []}
    previous, last_page = Counter(), None
    previous_forms = set()
    with ZipFile(path) as z:
        for page, root, dims in ordered_slides(z):
            result["pages"] = page
            if root.get("show", "1").lower() in ("0", "false", "off"):
                result["hidden"].append(page)
                continue
            boxes, row = geometry(root, dims)
            signals = result["signals"]
            if not boxes:
                result["limited_geometry"].append(page)
            if row:
                signals.append({"pages": [page], "check": "同排相似容器，确认内容是否真正并列"})
            common = sum((previous & boxes).values())
            total = sum((previous | boxes).values())
            if common >= 3 and common / total >= .8:
                signals.append({"pages": [last_page, page], "check": "正文布局相近，确认是否有对照或模板需要"})
            text = "\n".join("".join(t.text or "" for t in p.findall(".//{*}t"))
                             for p in root.findall(".//{*}p"))
            forms = Counter(re.findall(r"(不是|不仅|不只是)[^。！？\n]{1,45}?(?:而是|更是|还要|而且)", text))
            if any(n >= 2 for n in forms.values()):
                signals.append({"pages": [page], "check": "同页反复转折，检查每次对比是否补充了信息"})
            elif previous_forms.intersection(forms):
                signals.append({"pages": [last_page, page], "check": "连续页使用近似转折句，保留必要的概念区分"})
            previous_forms = set(forms)
            previous, last_page = boxes, page
            vague = re.findall(r"赋能|全面提升|构建闭环|打造闭环|深度融合|全方位|多维度|协同增效|"
                               r"\b(?:revolutionize|seamlessly|empower|holistic)\b", text, re.I)
            if len(vague) >= 2 or re.search(r"充分证明|完全解决|百分百准确|guaranteed success", text, re.I):
                signals.append({"pages": [page], "check": "核对抽象措辞或强结论，找出具体动作、证据及限制"})
    if not result["pages"]:
        raise ValueError("未找到有效页面")
    result["scope"] = "只读结构线索，仍需查看渲染和原文。未分析图片文字、演讲者备注或实际播放。"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pptx")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        result = inspect(args.pptx)
    except (OSError, BadZipFile, KeyError, ValueError, AttributeError, ET.ParseError, RuntimeError):
        parser.error("无法解析该演示，请检查文件、加密状态和页面关系，或改用渲染图人工审查。")
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    print(f"共 {result['pages']} 页，跳过的隐藏页 {result['hidden']}，缺少可比较正文几何的页面 {result['limited_geometry']}")
    for signal in result["signals"]:
        print("第 " + "、".join(map(str, signal["pages"])) + " 页  " + signal["check"])
    print(f"共 {len(result['signals'])} 条待复核线索。{result['scope']}")


if __name__ == "__main__":
    main()
