#!/usr/bin/env bash
set -euo pipefail

PDF_DIR="/app/data/source_pdf_docs"
TXT_DIR="/app/data/converted_txt_files"
STATE_FILE="/app/data/processed_files.txt"

mkdir -p "$TXT_DIR"
chmod 777 "$TXT_DIR"

touch "$STATE_FILE"
chmod 666 "$STATE_FILE"

echo "📂 Starting PDF preprocessing..."

for pdf in "$PDF_DIR"/*.pdf; do
    [ -e "$pdf" ] || continue

    filename=$(basename "$pdf")
    txt_output="$TXT_DIR/${filename%.pdf}.txt"

    # Skip already processed PDFs
    if grep -Fxq "$filename" "$STATE_FILE"; then
        echo "⏩ Skipping $filename — already processed"
        continue
    fi

    TMP_TXT="tmp_pdf_text.txt"
    OCR_PDF="ocr_output.pdf"

    # Extract text
    if pdftotext "$pdf" "$TMP_TXT"; then
        if [ -s "$TMP_TXT" ]; then
            echo "Text extracted from PDF: $filename"
        else
            echo "⚠️ No text found, running OCR..."
            ocrmypdf "$pdf" "$OCR_PDF"
            pdftotext "$OCR_PDF" "$TMP_TXT"
            rm -f "$OCR_PDF"
        fi
    else
        echo "❌ Failed to extract text from PDF: $filename"
        continue
    fi

    mv "$TMP_TXT" "$txt_output"
    chmod 666 "$txt_output"       
    echo "$filename" >> "$STATE_FILE"
    chmod 666 "$STATE_FILE"      
    echo "✅ Conversion completed → $txt_output"
done

echo "✅ All new PDFs processed!"
