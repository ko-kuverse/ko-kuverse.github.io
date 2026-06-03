from pypdf import PdfReader
pdf_path = r"d:\repo\analysis\CUG\文献综述\Lee et al.,_2011_AREPS.pdf"
reader = PdfReader(pdf_path)
# page numbers are 1-based in notes
sections = {
    '1_internal_structure': (15, 18),
    '2_building': (19, 20),
    '3_destroying': (21, 32),
}
for name, (s,e) in sections.items():
    chunks=[]
    for p in range(s,e+1):
        t = reader.pages[p-1].extract_text() or ''
        chunks.append(f"\n===== PAGE {p} =====\n"+t)
    out = "\n".join(chunks)
    with open(rf"d:\repo\analysis\CUG\文献综述\{name}.txt", "w", encoding="utf-8") as f:
        f.write(out)
print('done')
