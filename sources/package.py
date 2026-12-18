"""Build the end-user ZIP from an explicit list of distribution files."""

from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
NAME = "Mehrno-0.2.0"
if __name__ == "__main__":
    dest = ROOT / "downloads"
    dest.mkdir(exist_ok=True)
    files = [
        "INSTALL.txt",
        "NOTICE.md",
        "OFL.txt",
        "LICENSE-CODE",
        "assets/Mehrno-Specimen.pdf",
        "assets/reading.png",
        "assets/mehrno.png",
        "fonts/web/mehrno.css",
    ]
    files += sorted(
        p.relative_to(ROOT).as_posix()
        for p in (ROOT / "fonts").glob("*/*")
        if p.suffix in {".ttf", ".woff2"}
    )
    assert len(files) == 20
    rel = dest / (NAME + ".zip")
    hashes = []
    with ZipFile(rel, "w") as archive:
        for path in files:
            data = (ROOT / path).read_bytes()
            info = ZipInfo(NAME + "/" + path, (2026, 12, 18, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)
            hashes.append(sha256(data).hexdigest() + "  " + path)
    with ZipFile(rel) as archive:
        assert archive.testzip() is None
    (dest / "SHA256SUMS.txt").write_text(
        sha256(rel.read_bytes()).hexdigest()
        + "  downloads/"
        + rel.name
        + "\n"
        + "\n".join(hashes)
        + "\n"
    )
