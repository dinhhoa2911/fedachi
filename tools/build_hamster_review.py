"""Local H2.1 review diagram with an unchanged, explicitly supplied reference.

No AI/API, animation generation, image retouching, profile or pack writes.
Personal reference stays in the ignored output folder, outside distribution.
"""
import argparse
import base64
import hashlib
from html import escape
import json
from pathlib import Path
import zipfile


LAYOUTS = [
    ("wheel_run", "Wheel Run", "Bánh xe gỗ · chạy tại chỗ", "12 frame · 12 FPS · loop · 6 giây", 12, 12, True),
    ("drink_break", "Drink Break", "Bình bên phải · vòi ngang mõm", "24 frame · 12 FPS · một lượt 2 giây", 24, 12, False),
    ("nap_time", "Nap Time", "Đệm oval · cần dựng pose cuộn ngủ", "16 frame · 8 FPS · loop · 8 giây", 16, 8, True),
    ("pancake_pose", "Pancake Pose", "Tấm lót thấp · cần dựng pose nằm bẹp", "16 frame · 8 FPS · loop · 5 giây", 16, 8, True),
    ("tiny_kiss", "Tiny Kiss", "Không đạo cụ · cần dựng pose hôn", "12 frame · 12 FPS · một lượt 1 giây", 12, 12, False),
    ("desk_supervisor", "Desk Supervisor", "Bàn thấp · trang phục chưa chốt", "16 frame · 8 FPS · loop · 6 giây", 16, 8, True),
]
COLORS = {"Lông vàng kem": "#E9C991", "Bụng trắng": "#F8F2E8", "Mắt đỏ nâu": "#5D2A26",
          "Tai hồng dịu": "#D8ABA3", "Gỗ đạo cụ": "#B9916D", "Đệm xanh olive": "#737A58"}
PROPS = {
    "wheel_run": '<circle cx="128" cy="132" r="94" fill="none" stroke="#B9916D" stroke-width="7"/>'
                 '<path d="M128 38V226M34 132H222M62 66L194 198M62 198L194 66" stroke="#D6BE9D" stroke-width="2"/>'
                 '<rect x="44" y="228" width="168" height="8" rx="4" fill="#B9916D"/>',
    "drink_break": '<rect x="189" y="46" width="34" height="90" rx="13" fill="#DAE5DF" stroke="#718D83" stroke-width="3"/>'
                   '<rect x="192" y="42" width="28" height="12" rx="4" fill="#B9916D"/>'
                   '<path d="M206 136V150L176 164" fill="none" stroke="#718D83" stroke-width="5"/>'
                   '<path d="M230 64V228" stroke="#B9916D" stroke-width="5"/>',
    "nap_time": '<ellipse cx="128" cy="211" rx="88" ry="25" fill="#A8AD88" stroke="#737A58" stroke-width="3"/>'
                '<ellipse cx="128" cy="194" rx="59" ry="34" fill="none" stroke="#737A58" stroke-width="2" stroke-dasharray="5 4"/>',
    "pancake_pose": '<rect x="38" y="214" width="180" height="18" rx="9" fill="#D5BD9C"/>'
                    '<ellipse cx="128" cy="201" rx="72" ry="23" fill="none" stroke="#947759" stroke-width="2" stroke-dasharray="5 4"/>',
    "tiny_kiss": '<path d="M202 120C186 106 181 125 202 139C223 125 218 106 202 120Z" fill="#B87473" opacity="0.75"/>',
    "desk_supervisor": '<rect x="34" y="172" width="188" height="12" rx="5" fill="#B9916D"/>'
                       '<path d="M46 184V232M210 184V232" stroke="#B9916D" stroke-width="7"/>'
                       '<rect x="182" y="153" width="25" height="18" rx="3" fill="#737A58"/>',
}


def svg_root(content, width=256, height=256):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {width} {height}" width="{width}" height="{height}">{content}</svg>')


def image(uri, x, y, width, opacity=1):
    return f'<image x="{x}" y="{y}" width="{width}" height="{width}" opacity="{opacity}" xlink:href="{uri}"/>'


def stage(name, uri):
    ghost = .3 if name in {"nap_time", "pancake_pose", "tiny_kiss"} else 1
    return (PROPS[name] + image(uri, 60.5, 108.5, 135, ghost) +
            '<g class="guides" fill="none" stroke="#8E8280" stroke-width="1">'
            '<rect x="12" y="12" width="232" height="232" stroke-dasharray="4 5"/>'
            '<path d="M12 224H244M128 12V244" stroke-dasharray="3 6" opacity="0.6"/>'
            '<path d="M120 224H136M128 216V232" stroke="#9A4646" stroke-width="2"/></g>')


def build(reference, output):
    reference, output = Path(reference), Path(output)
    source_hash = hashlib.sha256(reference.read_bytes()).hexdigest()
    with zipfile.ZipFile(reference) as archive:
        if archive.getinfo("manifest.json").file_size > 1024*1024:
            raise ValueError("Oversized reference manifest")
        metadata = json.loads(archive.read("manifest.json"))
        preview = archive.getinfo(metadata["preview"])
        if preview.file_size > 8*1024*1024:
            raise ValueError("Oversized reference image")
        raw = archive.read(preview)
    if not raw.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("A PNG reference is required; no substitute is generated")
    uri = "data:image/png;base64," + base64.b64encode(raw).decode("ascii")
    output.mkdir(parents=True, exist_ok=False)
    (output / "reference.png").write_bytes(raw)  # Exact bytes, no alpha edits.
    cards = []
    for name, title, caption, timing, *_ in LAYOUTS:
        body = stage(name, uri)
        (output / (name+".svg")).write_text(svg_root(body), encoding="utf-8")
        cards.append(f'<article><h3>{title}</h3><div class="stage">{svg_root(body)}</div>'
                     f'<p>{caption}</p><small>{timing}</small></article>')
    swatches = ''.join(f'<span><i style="background:{color}"></i>{label}<small>{color}</small></span>'
                       for label, color in COLORS.items())
    page = '''<!doctype html><html lang="vi"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Itachi · Duyệt H2.1</title>
<style>
:root{--paper:#F8F1E6;--ink:#3B2A2B;--muted:#73655E;--stage-size:240px;--stage-bg:#F4E8D5}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.65 'Segoe UI',sans-serif}
main{max-width:1100px;margin:auto;padding:38px 28px}h1,h2,h3,p{margin:0 0 12px}h1,h2{font-family:Georgia,serif;font-weight:400;line-height:1.15}h1{font-size:48px}h2{font-size:30px;margin-top:30px}h3{font-size:20px;font-weight:600}
.intro{display:grid;grid-template-columns:300px 1fr;gap:38px;align-items:center;border-bottom:1px solid #D7C8B6;padding:24px 0 30px}
.reference{width:280px;aspect-ratio:1;background:#EDE0CA;border-radius:50%;display:grid;place-items:center}.reference img{width:240px;height:240px;object-fit:contain}
.note{border-left:3px solid #9A4646;padding-left:16px;color:var(--muted);max-width:72ch}.muted,small{color:var(--muted)}small{display:block}.swatches{display:flex;gap:18px;flex-wrap:wrap;margin:22px 0}.swatches span{font-size:13px}.swatches i{width:32px;height:22px;display:block;border:1px solid #BBAA95;border-radius:4px}
.controls{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:20px 0}button{font:inherit;background:transparent;border:1px solid #A99A86;border-radius:5px;padding:5px 12px;color:var(--ink);cursor:pointer}button[aria-pressed=true]{background:#737A58;border-color:#737A58;color:white}button:focus-visible{outline:3px solid #9A4646;outline-offset:3px}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px}article{border-top:2px solid #C8B99E;padding-top:15px}article p{font-size:14px;min-height:44px;margin-top:10px}.stage{width:min(100%,var(--stage-size));aspect-ratio:1;margin:auto;background:var(--stage-bg);border:1px solid #D5C6B0}.stage svg{width:100%;height:100%;display:block}.checker .stage{background:repeating-conic-gradient(#DDD 0% 25%,#FAFAFA 0% 50%) 0/16px 16px}.dark{--stage-bg:#302D35}.no-guides .guides{display:none}
.spec{border-top:1px solid #D7C8B6;margin-top:30px;padding-top:20px;display:grid;grid-template-columns:1fr 1fr;gap:24px}.spec p{max-width:62ch}footer{font-size:13px;margin-top:26px;color:var(--muted)}
@media(max-width:850px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}.intro{grid-template-columns:240px 1fr;gap:24px}.reference{width:230px}.reference img{width:210px}h1{font-size:36px}}
@media(max-width:580px){main{padding:24px 18px}.intro,.grid,.spec{grid-template-columns:1fr}.reference{margin:auto}h1{font-size:34px}article p{min-height:0}}
</style><main>
<h1>Duyệt Itachi &amp; đạo cụ</h1><p class="muted">H2.1 · Ngoại hình trước, hoạt ảnh sau · bản local, không gọi AI</p>
<div class="intro"><div class="reference"><img src="__URI__" alt="Ảnh Itachi nguyên bản từ preview của petpack"></div><div>
<h2>Giữ đúng Itachi</h2><p>Lông vàng kem, bụng trắng, mắt đỏ nâu, tai tròn và thân mũm mĩm. Giữ chất lông mềm theo ảnh đang có; không đổi sang hamster mẫu.</p>
<p class="note">Tham chiếu truy cập được: <code>samples/itachi.petpack → preview.png</code>. Chưa tìm thấy ảnh gốc riêng. Ảnh trong bản duyệt giữ nguyên byte, gồm cả viền alpha hiện có; chưa phải frame sản xuất sạch.</p>
<p>Bạn cần xác nhận đây đúng là Itachi, sắc lông/mắt phù hợp và bố cục đạo cụ bên dưới. Màu swatch là đề xuất, chưa khóa màu từ ảnh gốc.</p></div></div>
<div class="swatches">__SWATCHES__</div>
<h2>Sáu bố cục trên cùng canvas</h2><p class="note">Đây là sơ đồ bố cục với cùng ảnh tham chiếu, chưa tạo sáu tư thế hay hoạt ảnh. Ảnh mờ và nét đứt biểu thị vùng pose cần dựng. Dấu cộng đỏ: anchor (128, 224); viền đứt: lề an toàn 12 px.</p>
<div class="controls"><span>Nền:</span><button data-bg="light" aria-pressed="true">Sáng</button><button data-bg="dark" aria-pressed="false">Tối</button><button data-bg="checker" aria-pressed="false">Caro</button><button id="guides" aria-pressed="true">Khung / anchor</button></div>
<div class="controls"><span>Kích thước hiển thị:</span><button data-size="120" aria-pressed="false">120 px</button><button data-size="180" aria-pressed="false">180 px</button><button data-size="240" aria-pressed="true">240 px</button></div>
<div class="grid">__CARDS__</div>
<div class="spec"><div><h2>Thông số đề xuất</h2><p>Canvas mới 256 × 256, anchor (128, 224), lề 12 px. Base và sáu clip phải cùng thông số. FPS 8 hoặc 12; không crop hay scale riêng từng frame.</p><p>148 frame + tối đa 7 preview = 155 PNG. RGBA 38,75 MiB, dưới budget 128 MiB. Số byte nén/alpha/loop thực tế phải kiểm tra khi có tài nguyên.</p></div><div><h2>Chờ bạn duyệt</h2><p>Ảnh đúng Itachi? Giữ nét lông mềm này hay cần ảnh gốc khác? Bánh xe gỗ, bình bên phải, đệm olive, lót thấp và bàn gỗ có phù hợp? Supervisor đang để không trang phục; chưa tự chọn áo.</p><p>Chưa có H2.2–H2.5, H3 hoặc Keyboard Buddy. Không đổi player, mask, ZIP v1 hoặc dữ liệu cá nhân.</p></div></div>
<footer>Tham chiếu cá nhân chỉ có trong thư mục preview local, không đưa vào gói phân phối. Chưa thể duyệt tư thế ngủ/nằm/hôn thực tế từ bản sơ đồ này.</footer>
</main><script>
document.querySelectorAll('[data-bg]').forEach(b=>b.onclick=()=>{document.body.classList.remove('dark','checker');if(b.dataset.bg!=='light')document.body.classList.add(b.dataset.bg);document.querySelectorAll('[data-bg]').forEach(x=>x.setAttribute('aria-pressed',x===b?'true':'false'))});
document.querySelectorAll('[data-size]').forEach(b=>b.onclick=()=>{document.documentElement.style.setProperty('--stage-size',b.dataset.size+'px');document.querySelectorAll('[data-size]').forEach(x=>x.setAttribute('aria-pressed',x===b?'true':'false'))});
document.querySelector('#guides').onclick=e=>{document.body.classList.toggle('no-guides');e.target.setAttribute('aria-pressed',document.body.classList.contains('no-guides')?'false':'true')};
</script></html>'''.replace('__URI__', uri).replace('__SWATCHES__', swatches).replace('__CARDS__', ''.join(cards))
    (output / "index.html").write_text(page, encoding="utf-8")
    text = lambda x, y, content, size=18, color="#3B2A2B": f'<text x="{x}" y="{y}" font-family="Segoe UI" font-size="{size}" fill="{color}">{escape(content)}</text>'
    poster = '<rect width="1120" height="1220" fill="#F8F1E6"/>'
    poster += text(40, 58, 'Itachi · Duyệt ngoại hình & bố cục', 34)
    poster += text(40, 90, 'H2.1 · Ảnh tham chiếu giữ nguyên; đạo cụ là sơ đồ, chưa phải hoạt ảnh', 17, '#73655E')
    poster += image(uri, 50, 108, 210)
    for y, label in zip((150, 181, 212, 243, 274), ('Lông vàng kem · bụng trắng · mắt đỏ nâu', 'Tai tròn · thân mũm mĩm · giữ chất lông mềm', 'Nguồn: samples/itachi.petpack → preview.png', 'Chưa có ảnh gốc riêng; cần xác nhận đúng Itachi.', 'Canvas 256 × 256 · anchor (128, 224) · lề 12 px')):
        poster += text(300, y, label, 19)
    for index, (name, title, caption, timing, *_rest) in enumerate(LAYOUTS):
        x, y = 40+(index % 3)*360, 354+(index//3)*360
        poster += f'<g transform="translate({x} {y})">'
        poster += text(0, 0, title, 23) + '<rect x="0" y="16" width="256" height="256" rx="5" fill="#EFE3D0"/>'
        poster += f'<g transform="translate(0 16)">{stage(name, uri)}</g>'
        poster += text(0, 299, caption, 15) + text(0, 322, timing, 14, '#73655E') + '</g>'
    poster += text(40, 1106, 'Cùng ảnh tham chiếu ở sáu ô; ảnh mờ/nét đứt = pose chưa dựng. Đạo cụ chưa chốt.', 17)
    poster += text(40, 1136, 'Chờ duyệt: đúng Itachi? màu lông/mắt? đạo cụ? Supervisor không trang phục hay cần ảnh áo?', 17)
    poster += text(40, 1170, '155 PNG dự kiến · 38,75 MiB RGBA · không đổi ZIP v1 · chưa tạo frame H2.2–H2.5', 16, '#73655E')
    (output / "contact-sheet.svg").write_text(svg_root(poster, 1120, 1220), encoding="utf-8")
    report = {"reference_package_sha256": source_hash, "reference_png_sha256": hashlib.sha256(raw).hexdigest(),
              "reference_original_photo_available": False, "reference_substituted": False,
              "source_png_unchanged": (output / "reference.png").read_bytes() == raw,
              "canvas": [256, 256], "anchor": [128, 224], "safe_margin": 12,
              "planned_frames": 148, "max_png_with_previews": 155, "planned_rgba_bytes": 155*256*256*4,
              "actions": {n: {"frames": count, "fps": fps, "loop": loop} for n, _, _, _, count, fps, loop in LAYOUTS},
              "ai_api_called": False, "animation_frames_created": 0, "approval": "pending"}
    (output / "review-spec.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    assert hashlib.sha256(reference.read_bytes()).hexdigest() == source_hash
    return report


def render_review(output):
    import os
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    from PySide6.QtGui import QImage, QPainter, QFontDatabase
    from PySide6.QtCore import Qt
    from PySide6.QtSvg import QSvgRenderer
    app = QApplication.instance() or QApplication([])
    # Offscreen Windows may expose no system fonts. Register in process only;
    # never install, download or copy a font into the preview/distribution.
    if not QFontDatabase.families():
        font = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts/segoeui.ttf"
        if not font.exists() or QFontDatabase.addApplicationFont(str(font)) < 0:
            raise RuntimeError("No local font for SVG review; open index.html instead")
    renderer = QSvgRenderer(str(Path(output) / "contact-sheet.svg"))
    assert renderer.isValid()
    result = QImage(renderer.defaultSize(), QImage.Format.Format_ARGB32_Premultiplied)
    result.fill(Qt.GlobalColor.transparent)
    painter = QPainter(result)
    renderer.render(painter)
    painter.end()
    assert result.save(str(Path(output) / "contact-sheet.png"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reference-petpack", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--render", action="store_true", help="Render SVG review diagram using existing local Qt")
    args = parser.parse_args()
    report = build(args.reference_petpack, args.output)
    if args.render:
        render_review(args.output)
    print(json.dumps(report, indent=2))
