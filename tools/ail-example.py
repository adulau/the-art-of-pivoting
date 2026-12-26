"""Load the book's examples into a dedicated, local ail-project-docker deployment."""

import base64
import inspect
import json
from pathlib import Path
import subprocess
import sys


def load_examples(images):
    import base64
    import io
    import os
    import sys
    from urllib.parse import urlencode

    sys.path.insert(0, os.environ["AIL_BIN"])
    from PIL import Image
    from pyzbar.pyzbar import decode
    from lib.objects import BarCodes, DomHashs, Domains, FilesNames, GTrackers
    from lib.objects import Images, Items, QrCodes, SSHKeys

    paths = {}
    date = "20261107"

    def link(obj, other):
        if not obj.are_correlated(other):
            obj.add(date, other)
        if not other.are_correlated(obj):
            raise RuntimeError(f"Missing link to {other.get_global_id()}")

    def show(title, obj, types, level=0):
        params = dict(type=obj.type, id=obj.get_id(), filter=types, level=level)
        paths[title] = f"/correlation/show?{urlencode(params)}"

    # Saved observations only. The key fingerprint and tracker are training values.
    key = SSHKeys.create("SHA256:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA", "ssh-ed25519")
    tracker = GTrackers.create("G-TRAINING17")
    pages = [
        ("portal-alpha.example", "<main><h1>Service notice</h1></main>"),
        ("portal-beta.example", "<main><h1>Avis de service</h1></main>"),
        ("shared-host.example", "<main><p>Archive</p></main>"),
    ]
    layouts = []
    for index, (host, html) in enumerate(pages):
        domain = Domains.Domain(host)
        domain.update_daterange(date)
        layout = DomHashs.create(html)
        layouts.append(layout.get_id())
        link(layout, domain)
        link(tracker, domain)
        if index < 2:
            link(key, domain)
            shared_layout = layout
    if layouts[0] != layouts[1] or layouts[0] == layouts[2]:
        raise ValueError("Unexpected DOM grouping")
    show("Mixed evidence", key, "ssh-key,domain,gtracker", 2)
    show("Page structure", shared_layout, "dom-hash,domain")
    show("Analytics", tracker, "gtracker,domain")

    reports = [
        (17, "statement.pdf", "A"),
        (23, "statement.pdf", "B"),
        (31, "notice.pdf", "A"),
    ]
    for number, name, digest in reports:
        report = Items.Item(f"pivot-book/2026/11/07/report-{number}.gz")
        content = f"Training report {number}\nAttachment: {name}\nDigest label: {digest}\n".encode()
        if not report.exists():
            report.create(content)
        if report.get_content(r_type="bytes") != content:
            raise RuntimeError(f"Different content at {report.get_id()}")
        filename = FilesNames.FileName(name)
        link(filename, report)
        if number == 17:
            show("Filename", filename, "file-name,item")

    for name, encoded in images.items():
        raw = base64.b64decode(encoded)
        code, = decode(Image.open(io.BytesIO(raw)))
        value = code.data.decode()
        if name.startswith("notice-"):
            number = 18 if name == "notice-3-qr.png" else 17
            expected = ("QRCODE", f"https://notices.example/advisories/{number}")
        else:
            expected = ("CODE128", "NOTICE-17")
        if (code.type, value) != expected:
            raise ValueError(f"Unexpected code in {name}")
        image = Images.create(raw)
        image.update_daterange(date)
        codes = QrCodes if code.type == "QRCODE" else BarCodes
        obj = codes.create(value, image)
        link(obj, image)
        if name == "notice-1-qr.png":
            show("QR code", obj, "qrcode,image")
        if name == "label-1.png":
            show("Barcode", obj, "barcode,image")
            # Recorded offline with the quantized Xenova/vit-gpt2-image-captioning model.
            # Replay the actual output, including its error, without a model download.
            image.add_description_model(
                "vit-gpt2-image-captioning", "a picture of a white and black painting"
            )
            show("Image", image, "image,barcode")

    for title, path in paths.items():
        print(f"{title}  {path}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 tools/ail-example.py /path/to/ail-project-docker")
    script = Path(__file__).resolve()
    book = script.parents[1] / "book"
    files = [book / f"img/misp-3/notice-{i}-qr.png" for i in (1, 2, 3)]
    files += [book / f"examples/ail/label-{i}.png" for i in (1, 2)]
    data = {p.name: base64.b64encode(p.read_bytes()).decode() for p in files}
    # Use the running web container's pinned AIL libraries and local configuration.
    program = inspect.getsource(load_examples) + (
        "\nimport json, sys\nload_examples(json.load(sys.stdin))"
    )
    result = subprocess.run(
        ["docker", "compose", "exec", "-T", "web", "python", "-c", program],
        cwd=sys.argv[1], text=True, input=json.dumps(data),
    )
    sys.exit(result.returncode)
