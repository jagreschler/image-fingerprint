import html
from pathlib import Path

from image_fingerprint.value_objects.folder_overlap import FolderOverlap

_STYLE = "img{max-width:240px;height:auto}.pair{display:flex;gap:16px}"


class RenderDuplicateReport:
    def call(self, *, overlaps: tuple[FolderOverlap, ...]) -> str:
        sections = []
        for overlap in overlaps:
            sections.append(self._section(overlap=overlap))
        body = "\n".join(sections)
        return (
            "<!DOCTYPE html>\n"
            "<html>\n"
            "<head>\n"
            '<meta charset="utf-8">\n'
            "<title>Likely duplicates</title>\n"
            f"<style>{_STYLE}</style>\n"
            "</head>\n"
            "<body>\n"
            f"{body}\n"
            "</body>\n"
            "</html>\n"
        )

    def _section(self, *, overlap: FolderOverlap) -> str:
        count = overlap.count
        if count == 1:
            label = "likely duplicate"
        else:
            label = "likely duplicates"
        title = (
            f"{count} {label}: {html.escape(overlap.left)} &lt;-&gt; "
            f"{html.escape(overlap.right)}"
        )
        rows = []
        for pair in overlap.pairs:
            left_figure = self._figure(
                path=pair.left_path,
                folder=pair.left_folder,
                distance=pair.distance,
            )
            right_figure = self._figure(
                path=pair.right_path,
                folder=pair.right_folder,
                distance=pair.distance,
            )
            rows.append(f'<div class="pair">{left_figure}{right_figure}</div>')
        body = "\n".join(rows)
        return f"<section>\n<h2>{title}</h2>\n{body}\n</section>"

    def _figure(self, *, path: str, folder: str, distance: int) -> str:
        photo = Path(path)
        uri = photo.as_uri()
        src = html.escape(uri, quote=True)
        name = html.escape(photo.name)
        place = html.escape(folder)
        return (
            "<figure>"
            f'<img src="{src}" alt="{name}" loading="lazy">'
            f"<figcaption>{name}<br>{place}<br>distance {distance}</figcaption>"
            "</figure>"
        )
