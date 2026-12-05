import fitz  # PyMuPDF

SOURCE = "data/pdfs/wipro_brsr.pdf"
PAGE_NUMBER = 31          # PDF page 31 = Scope 1 and 2 emissions table
OUT_IMAGE = "data/scanned/wipro_p31_scan.png"
OUT_PDF = "data/scanned/wipro_p31_scanned.pdf"

src = fitz.open(SOURCE)
page = src[PAGE_NUMBER - 1]

# Render the page as a picture at 200 dpi, like a scanner would
pix = page.get_pixmap(dpi=200)
pix.save(OUT_IMAGE)

# Build a new PDF that contains only that picture, with no text layer
out = fitz.open()
new_page = out.new_page(width=page.rect.width, height=page.rect.height)
new_page.insert_image(new_page.rect, filename=OUT_IMAGE)
out.save(OUT_PDF)

print("Created:", OUT_PDF)
print("Text characters in new PDF:", len(out[0].get_text().strip()), "(should be 0)")
print("Text characters in original page:", len(page.get_text().strip()))