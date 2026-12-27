"""Load the book's examples into a dedicated, local ail-project-docker deployment."""

import base64
import inspect
import json
from pathlib import Path
import subprocess
import sys


def load_examples(images):
    import base64
    import hashlib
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
    tracker = GTrackers.create("G-NACRES0217")
    pages = [
        ("delta-port.example", "<main><h1>Delta Port</h1><p>North Pier display</p></main>"),
        ("delta-dispatch.example", "<main><h1>Delta Dispatch</h1><p>Service digest 18</p></main>"),
        ("cairn-radio.example", "<main><p>Cairn Radio script 19</p></main>"),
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

    # The QR images carry the exact decoded notice texts from the Delta Port lab.
    display = "Delta Port | North Pier display | Log 17"
    printer = "Delta Port | South Pier printer | Log 20"
    notices = {
        "delta-wire": (21, "delta-port.txt", display),
        "delta-port-kiosk": (22, "azure-ro-pax.txt", display),
        "delta-tickets": (23, "delta-port.txt", printer),
        "delta-port-panel": (24, "azure-ro-pax.txt", printer),
    }

    def load_image(name, kind, expected):
        raw = base64.b64decode(images[name], validate=True)
        with Image.open(io.BytesIO(raw)) as img:
            codes = decode(img)
        if len(codes) != 1 or (codes[0].type, codes[0].data) != (kind, expected.encode()):
            raise ValueError(f"Unexpected code in {name}")
        image = Images.create(raw)
        image.update_daterange(date)
        objects = QrCodes if kind == "QRCODE" else BarCodes
        obj = objects.create(codes[0].data.decode(), image)
        link(obj, image)
        return image, obj

    for source, (number, filename, card) in notices.items():
        _, qr = load_image(f"{source}.png", "QRCODE", card)
        # Model how each desk saved the card. The decoded ID covers the text alone.
        report = Items.Item(f"{source}/2026/11/07/notice-{number}.gz")
        digest = hashlib.sha1(card.encode()).hexdigest()
        content = (
            f"Delta Port notice {number}\nAttachment: {filename}\n"
            f"Card: {card}\nDecoded ID: {digest}\n"
        ).encode()
        if not report.exists():
            report.create(content)
        if report.get_content(r_type="bytes") != content:
            raise RuntimeError(f"Different content at {report.get_id()}")
        attachment = FilesNames.FileName(filename)
        link(attachment, report)
        if number == 21:
            show("Filename", attachment, "file-name,item")
            show("QR code", qr, "qrcode,image")

    load_image("label-1.png", "CODE128", "DELTA-PORT-17")
    kiosk, barcode = load_image("label-2.png", "CODE128", "DELTA-PORT-17")
    show("Barcode", barcode, "barcode,image")
    # Replay the local ViT–GPT2 result only for the exact image that produced it.
    if kiosk.get_id() != "9fb22099b9d0544ac2efb4a7153d4248e05cfe88bdcc031fefa7a0d44d8a86db":
        raise ValueError("The kiosk label changed. Regenerate its caption.")
    kiosk.add_description_model(
        "vit-gpt2-image-captioning", "a close up of a sign for a hotel"
    )
    show("Image", kiosk, "image,barcode")

    for title, path in paths.items():
        print(f"{title}  {path}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 tools/ail-example.py /path/to/ail-project-docker")
    script = Path(__file__).resolve()
    book = script.parents[1] / "book"
    files = [book / "examples/ail" / f"{stem}.png" for stem in (
        "delta-wire", "delta-port-kiosk", "delta-tickets", "delta-port-panel",
        "label-1", "label-2",
    )]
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
