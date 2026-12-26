import hashlib
import json
import pathlib
import shutil
import subprocess
from urllib.parse import quote

import fitz

ROOT = pathlib.Path(__file__).resolve().parents[1]


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args], text=True).strip()


def url(path):
    return quote(str(path).replace('\\', '/'), safe='/')


all_galleries = []
for dest in sorted(ROOT.glob('Electronics-II-Lab-*')):
    source = dest
    figures = sorted(p for p in dest.rglob('*') if p.is_file() and p.suffix.lower() in {'.png', '.jpg', '.jpeg', '.svg', '.webp', '.gif'} and 'galleries' not in p.parts)
    docs = sorted((dest / 'docs').glob('*.pdf'))
    document_rows = []
    seen_pdf = {}
    for pdf in docs:
        fingerprint = sha256(pdf)
        if fingerprint in seen_pdf:
            gallery = seen_pdf[fingerprint]
            doc = fitz.open(pdf)
            document_rows.append((pdf, len(doc), gallery, fingerprint))
            doc.close()
            continue
        doc = fitz.open(pdf)
        gallery_dir = dest / 'galleries' / pdf.stem
        gallery_dir.mkdir(parents=True, exist_ok=True)
        lines = ['# ' + pdf.stem.replace('-', ' ').title() + ': complete page gallery', '', '[All experiment galleries](../../GALLERY.md) · [English experiment guide](../../README.md)', '', f'[Original PDF](../../{url(pdf.relative_to(dest))}) · **{len(doc)} pages**', '', 'Every PDF page is rendered in its original order, including calculations, diagrams, tables, waveforms, and photographs. Click an image to inspect it at full size. The PDF remains the original reference for vector detail. These images document the supplied work; no measurements have been added.', '']
        page_titles = []
        for i, page in enumerate(doc):
            name = f'page-{i+1:03}.jpg'
            output = gallery_dir / name
            page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False).save(output, jpg_quality=90)
            text = page.get_text().strip()
            # Keep original page context without claiming an automatic translation.
            page_titles.append({'page': i+1, 'image': str(output.relative_to(dest)), 'original_text_available': bool(text)})
            lines += [f'## Page {i+1}', '', f'[![{pdf.stem}: page {i+1}]({name})]({name})', '']
        gallery = gallery_dir / 'README.md'
        gallery.write_text('\n'.join(lines))
        (gallery_dir / 'pages.json').write_text(json.dumps({'pdf': str(pdf.relative_to(dest)), 'pdf_sha256': fingerprint, 'page_count': len(doc), 'render_dpi': 144, 'pages': page_titles}, indent=2) + '\n')
        seen_pdf[fingerprint] = gallery
        document_rows.append((pdf, len(doc), gallery, fingerprint))
        print(source.name, pdf.name, len(doc), 'pages', flush=True)
        doc.close()

    gallery_root = dest / 'galleries'
    gallery_root.mkdir(exist_ok=True)
    figure_pages = []
    for start in range(0, len(figures), 30):
        part = gallery_root / f'original-figures-{start//30+1:02}.md'
        lines = ['# Original circuit, simulation, and measurement images', '', '[All experiment galleries](../GALLERY.md) · [English explanations](../README.md)', '', 'These are the original image files preserved from the source repository. Their filenames retain their original meaning; use the experiment guide to distinguish simulation results from bench measurements.', '']
        for fig in figures[start:start+30]:
            rel = url('../' + str(fig.relative_to(dest)))
            lines += [f'### {fig.relative_to(dest)}', '', f'[![{fig.stem}]({rel})]({rel})', '']
        part.write_text('\n'.join(lines))
        figure_pages.append(part)

    index = ['# Complete experiment galleries', '', '[English experiment guide](README.md) · [Collection index](../README.md)', '', '## Documents: every page', '', '| Document | Pages | Complete gallery |', '| --- | ---: | --- |']
    for pdf, pages, gallery, fingerprint in document_rows:
        index.append(f'| [{pdf.name}]({url(pdf.relative_to(dest))}) | {pages} | [All page images]({url(gallery.relative_to(dest))}) |')
    index += ['', '## All original image files', '', f'The original source snapshot contains **{len(figures)} standalone images**. The galleries below include every one, in batches of 30 for manageable loading.', '']
    for i, part in enumerate(figure_pages):
        index.append(f'* [Original images {i*30+1}-{min((i+1)*30,len(figures))}]({url(part.relative_to(dest))})')
    if source.name.startswith('Electronics-II-Lab-05'):
        index += ['', '## Document status', '', 'This experiment has prelab calculations, illustrated prelab revisions, and simulation records. A separate bench report was not present in the source repository or in the ElecLab2 saved-file folder checked for this migration. The additional `prelab-library-final.pdf` preserves the final saved prelab from 8 December 2026. It is included as a distinct revision, without replacing the existing PDFs or labeling simulated data as physical measurements.']
    index += ['', 'The original PDFs and original source files are preserved. Alternate and earlier revisions are explicitly labeled by their existing filenames. PDF page galleries include figures embedded in the documents even when they had no separate image file in the source.']
    (dest / 'GALLERY.md').write_text('\n'.join(index) + '\n')
    all_galleries.append({'experiment': source.name, 'original_standalone_images': len(figures), 'pdf_documents': len(document_rows), 'pdf_pages_including_revisions': sum(x[1] for x in document_rows), 'rendered_unique_pages': sum(len(json.loads((p.parent/'pages.json').read_text())['pages']) for p in set(seen_pdf.values()))})

(ROOT / 'GALLERY-INVENTORY.json').write_text(json.dumps(all_galleries, indent=2) + '\n')
print(json.dumps(all_galleries, indent=2), flush=True)
