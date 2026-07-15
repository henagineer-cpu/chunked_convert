"""
巨大PDFをメモリ枯渇（OOM）させずにMarkdownへ変換するスクリプト。

docling は PDF の全ページを一度にメモリへ展開するため、数千ページ規模の
PDF を単発の `docling convert` で処理するとメモリを使い切ってクラッシュする。
このスクリプトは page_range で 200 ページずつ変換 → 出力ファイルに逐次追記 →
チャンクごとに gc.collect() でメモリを解放することで、RSS を一定に保つ。
（OCR は無効。テキスト主体のPDF向け。）

動作確認済み環境（2026-07-07）:
    Python   : 3.12.3
    OS       : WSL2 (Linux 6.6, glibc 2.39) / メモリ16GB + swap 4GB
    docling      : 2.110.0

使い方:
    python chunked_convert.py <入力PDF> <出力.md> <総ページ数>

引数:
    入力PDF     変換元のPDFファイルパス
    出力.md     出力するMarkdownファイルパス（毎回新規作成し追記していく）
    総ページ数  PDFの総ページ数。以下で確認できる:
                    python -c "import pypdfium2 as p; print(len(p.PdfDocument('file.pdf')))"

例:
    python chunked_convert.py hoge.pdf hoge.md 1120


"""

import sys, gc, time, os
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions

CHUNK = 200  # 1バッチのページ数（メモリが厳しければ小さくする）

pdf_path = sys.argv[1]
out_path = sys.argv[2]
total = int(sys.argv[3])
chunk = CHUNK

# OCR disabled to keep memory low
opts = PdfPipelineOptions()
opts.do_ocr = False
conv = DocumentConverter(
    format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=opts)}
)

# fresh output file
with open(out_path, "w", encoding="utf-8") as f:
    f.write("")

start = 1
while start <= total:
    end = min(start + chunk - 1, total)
    t0 = time.time()
    res = conv.convert(pdf_path, page_range=(start, end))
    md = res.document.export_to_markdown()
    with open(out_path, "a", encoding="utf-8") as f:
        if start > 1:
            f.write("\n\n")
        f.write(md)
    del res, md
    gc.collect()
    print(f"[{os.path.basename(pdf_path)}] pages {start}-{end}/{total} done in {time.time()-t0:.1f}s", flush=True)
    start = end + 1

print(f"FINISHED {pdf_path} -> {out_path}", flush=True)
