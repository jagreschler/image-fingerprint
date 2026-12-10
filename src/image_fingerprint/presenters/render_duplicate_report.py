import html
from pathlib import Path

from image_fingerprint.value_objects.duplicate_pair import DuplicatePair

_STYLE = "img{max-width:240px;height:auto}.pair{display:flex;gap:16px}"


class RenderDuplicateReport:
    def call(self, *, pairs: tuple[DuplicatePair, ...]) -> str:
        sections = self._sections(pairs)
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

    def _sections(self, pairs: tuple[DuplicatePair, ...]) -> tuple[str, ...]:
        grouped: dict[tuple[str, str], list[DuplicatePair]] = {}
        for pair in pairs:
            key = (pair.left_folder, pair.right_folder)
            grouped.setdefault(key, []).append(pair)
        sections = []
        for key, items in grouped.items():
            ordered = tuple(sorted(items, key=lambda item: (item.left_path, item.right_path)))
            section = self._section(left=key[0], right=key[1], pairs=ordered)
            sections.append((len(ordered), key[0], key[1], section))
        sections.sort(key=lambda item: (-item[0], item[1], item[2]))
        rendered = []
        for item in sections:
            rendered.append(item[3])
        return tuple(rendered)

    def _section(
        self,
        *,
        left: str,
        right: str,
        pairs: tuple[DuplicatePair, ...],
    ) -> str:
        count = len(pairs)
        if count == 1:
            label = "likely duplicate"
        else:
            label = "likely duplicates"
        title = f"{count} {label}: {html.escape(left)} &lt;-&gt; {html.escape(right)}"
        rows = []
        for pair in pairs:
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
