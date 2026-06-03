from pypdf import PdfReader
pdf_path = r"d:\repo\analysis\CUG\文献综述\Lee et al.,_2011_AREPS.pdf"
reader = PdfReader(pdf_path)
print('pages', len(reader.pages))
for i in range(0,10):
    t = (reader.pages[i].extract_text() or '').replace('\n',' ')
    print(f'PAGE {i+1}: {t[:800]}')
