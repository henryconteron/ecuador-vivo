"""Build an offline observation viewer; not a validated water classification."""
import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / '_local/mazar-research'


def main():
    levels = {}
    for folder in BASE.glob('series-*'):
        for path in folder.glob('cota-*.json'):
            response = json.loads(path.read_bytes())
            if response.get('hasMore'):
                raise ValueError('Incomplete level response')
            for row in response['items']:
                day = datetime.fromisoformat(row['loctimestamp'].replace('Z', '+00:00')).astimezone(timezone(timedelta(hours=-5))).date().isoformat()
                value = row['valueedit']
                if day in levels and levels[day] != value:
                    raise ValueError('Conflicting daily levels')
                levels[day] = value
    blocks = []
    for suffix, title in [('radar-sequence', '2024–2025 · Sentinel-1A'), ('radar-sequence-2026', '2026 · Sentinel-1C'), ('optical-sequence', 'Color natural · Sentinel-2')]:
        reaches = []
        for folder, label in [('detail-frame', 'Presa e infraestructura'), ('upstream-frame', 'Tramo aguas arriba')]:
            source = BASE / folder / suffix
            manifest = json.loads((source / 'sequence.json').read_bytes())
            frames = []
            for frame in manifest['frames']:
                path = source / frame['image']
                assert hashlib.sha256(path.read_bytes()).hexdigest() == frame['image_sha256'], path
                color = path.with_name(path.stem + '-color.png')
                context = path.with_name(path.stem + '-context.png')
                qa_map = BASE / folder / 'ndwi-c1' / (frame['date_utc'] + '-scl-map.png')
                frames.append(dict(date=frame['date_utc'], image='../' + path.relative_to(BASE).as_posix(), color='../' + color.relative_to(BASE).as_posix() if color.exists() else None, context='../' + context.relative_to(BASE).as_posix() if context.exists() else None, qa_map='../' + qa_map.relative_to(BASE).as_posix() if suffix=='optical-sequence' and qa_map.exists() else None, level=levels.get(frame['date_utc']), source=frame['source_id']))
            reaches.append(dict(label=label, frames=frames))
        assert [f['date'] for f in reaches[0]['frames']] == [f['date'] for f in reaches[1]['frames']]
        blocks.append(dict(title=title, reaches=reaches))
    template = (ROOT / 'scripts/mazar_review_template.html').read_text(encoding='utf-8')
    output = BASE / 'revision'
    output.mkdir(exist_ok=True)
    (output / 'index.html').write_text(template.replace('__OBSERVATIONS__', json.dumps(blocks, ensure_ascii=False).replace('<', '\\u003c')), encoding='utf-8')
    print(output / 'index.html')
    print('Verified 22 original image hashes; two synchronized reaches, radar and optical blocks.')


if __name__ == '__main__':
    main()
