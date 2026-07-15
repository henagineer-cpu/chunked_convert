# chunked_convert.py

巨大 PDF を docling でメモリ枯渇（OOM）させずに Markdown へ変換するスクリプト。

## 背景

docling は PDF の全ページを一度にメモリへ展開するため、数千ページ規模の PDF を単発で処理するとメモリを使い切ってクラッシュする。このスクリプトは 200 ページ単位のバッチ変換でメモリを一定に保つ。

## 動作確認済み環境

| 項目 | バージョン |
|---|---|
| Python | 3.12.3 |
| OS | WSL2 (Linux 6.6) |
| docling | 2.110.0 |
| メモリ | 16GB + swap 4GB |

## インストール

```bash
# docling を venv にインストール
mkdir -p ~/venvs
python3 -m venv ~/venvs/docling
~/venvs/docling/bin/pip install docling
```

## 使い方

```bash
# 1. PDF のページ数を確認
python -c "import pypdfium2 as p; print(len(p.PdfDocument('hoge.pdf')))"

# 2. バッチ変換を実行
~/venvs/docling/bin/python chunked_convert.py hoge.pdf hoge.md 3120
```

### 引数

| 引数 | 説明 |
|---|---|
| 入力PDF | 変換元の PDF ファイルパス |
| 出力.md | 出力する Markdown ファイルパス |
| 総ページ数 | PDF の総ページ数 |

### オプション

スクリプト内の `CHUNK` 変数でバッチサイズを調整できる（デフォルト: 200）。メモリが厳しい場合は小さくする。

## 仕組み

1. `page_range=(start, end)` で 200 ページずつ変換
2. 結果を `export_to_markdown()` で出力ファイルに追記
3. バッチごとに `del` + `gc.collect()` でメモリ解放

OCR は無効（`do_ocr=False`）。テキスト主体の PDF 向け。

## 処理速度の目安

- 200 ページあたり約 250〜340 秒（CPU、レイアウト＋表構造解析あり）
- 高速化したい場合はコード内で `opts.do_table_structure = False` を追加
