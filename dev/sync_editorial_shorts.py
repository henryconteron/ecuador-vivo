"""Compile approved text only; never rebuild diagrams or source observations.

This supersedes the obsolete 32-second batch assembler for these three shorts.
Inputs are the bounded editorial-updates.json; timing, art and credits stay put.
"""
import html
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HUB = REPO / 'videos' / 'expedicion-lote-20261013'
SCENES = ['01-pregunta', '02-mecanismo', '03-evidencia', '04-limite', '05-cierre']
CUTS = [0, 4, 11, 18, 26, 32]
ALLOWED = {'halley-sin-cometa', 'suave-no-significa-mas-datos', 'un-mapa-rojo-no-es-temperatura'}


def cues(text, start, end):
    """Two short reading chunks when a whole paragraph will not fit the rail."""
    if len(text) < 100:
        return [(start, end, text)]
    words = text.split()
    middle = len(words) // 2
    candidates = [i + 1 for i, word in enumerate(words[:-1]) if word.endswith(('.', '?', ':', ';', ','))]
    split = min(candidates, key=lambda i: abs(i - middle)) if candidates else middle
    if split < 4 or len(words) - split < 4:
        split = middle
    boundary = round((start + (end - start) * split / len(words)) * 30) / 30
    return [(start, boundary, ' '.join(words[:split])), (boundary, end, ' '.join(words[split:]))]


def stamp(seconds):
    ms = round(seconds * 1000)
    return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'


def srt_text(captions):
    rows = [cue for i, text in enumerate(captions) for cue in cues(text, CUTS[i], CUTS[i + 1])]
    return '\n\n'.join(f'{i}\n{stamp(start)} --> {stamp(end)}\n{text}' for i, (start, end, text) in enumerate(rows, 1)) + '\n'


def overlay(source, captions):
    if len(captions) != len(SCENES):
        raise ValueError('The approved composition has exactly five scenes')
    root = re.search(r'(<div\b[^>]*\bid="root"[^>]*>).*?(</div><script>)', source, re.S)
    if not root:
        raise ValueError('Unknown caption overlay; leave it untouched')
    body = []
    for i, text in enumerate(captions):
        for j, (start, end, chunk) in enumerate(cues(text, CUTS[i], CUTS[i + 1])):
            body.append(f'<div id="cap-{i}-{j}" data-hf-id="editorial-cap-{i}-{j}" class="clip cap-group" data-start="{start:.6f}" data-duration="{end-start:.6f}" data-track-index="1"><p>{html.escape(chunk)}</p></div>')
    source = source[:root.start()] + root.group(1) + ''.join(body) + root.group(2) + source[root.end():]
    source = source.replace('.cap-group p{margin:0;max-width:100%}', '.cap-group p{margin:0;max-width:100%;width:100%;text-align:center}')
    return source


def main():
    approved = json.loads((HUB / 'editorial-updates.json').read_text(encoding='utf-8'))
    for slug, update in approved['films'].items():
        if slug not in ALLOWED or len(update['captions']) != 5:
            raise ValueError(f'Outside bounded compiler scope: {slug}')
        project = REPO / 'videos' / slug
        captions = update['captions']
        caption_file = project / 'compositions' / 'captions.html'
        caption_file.write_text(overlay(caption_file.read_text(encoding='utf-8'), captions), encoding='utf-8')
        narration = '# Guion para la voz de Henry · revisión 22 octubre 2026\n\nSin audio sintético. Cortes orientativos: ajustar a la voz real antes de exportar.\n\n'
        narration += '\n\n'.join(f'## {scene} · {CUTS[i]}–{CUTS[i+1]} s\n\n{captions[i]}' for i, scene in enumerate(SCENES)) + '\n'
        (project / 'NARRACION.md').write_text(narration, encoding='utf-8')
        (project / 'subtitulos-guia.srt').write_text(srt_text(captions), encoding='utf-8')
        evidence_file = project / 'evidence.json'
        evidence = json.loads(evidence_file.read_text(encoding='utf-8-sig'))
        evidence['reviewed_at'] = approved['reviewed_at']
        evidence['editorial_review'] = update['decision']
        evidence['audio_state'] = approved['audio_state']
        urls = {item['url'] for item in evidence['sources']}
        evidence['sources'] += [item for item in update['sources_added'] if item['url'] not in urls]
        evidence_file.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        storyboard = project / 'STORYBOARD.md'
        text = storyboard.read_text(encoding='utf-8')
        for i, scene in enumerate(SCENES, 1):
            pattern = rf'(## Frame {i} .*?)(?=\n## Frame |\Z)'
            match = re.search(pattern, text, re.S)
            if match:
                block = re.sub(r'(?m)^(narrativeRole|keyMessage):.*$', lambda m: m.group(1) + ': ' + captions[i-1], match.group())
                block = re.sub(r'Caption reference only, DO NOT print:.*', 'Caption reference only, DO NOT print: ' + json.dumps(captions[i-1], ensure_ascii=False) + '.', block)
                text = text[:match.start()] + block + text[match.end():]
        storyboard.write_text(text, encoding='utf-8')
        print(f'{slug}: text synced; 32 s, diagrams and credits untouched')


if __name__ == '__main__':
    main()
