from pypdf import PdfReader
import re
pdf_path = r"d:\repo\analysis\CUG\文献综述\Lee et al.,_2011_AREPS.pdf"
reader = PdfReader(pdf_path)
patterns=[
    r"INTERNAL STRUCTURE OF CONTINENTAL MANTLE",
    r"INTERNAL STRUCTURE OF COMTINENTAL MANTLE",
    r"BUILDING CONTINENTAL MANTLE",
    r"DESTROYING CONTINENTAL MANTLE",
]
for i,p in enumerate(reader.pages, start=1):
    t=(p.extract_text() or " ")
    for pat in patterns:
        if re.search(pat, t, re.IGNORECASE):
            print(f"PAGE {i}: {pat}")
            break
