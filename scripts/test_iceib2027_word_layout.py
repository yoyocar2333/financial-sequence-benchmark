"""Regression tests for the Word repair, using synthetic documents only."""
import tempfile,unittest,zipfile
from pathlib import Path
from lxml import etree as E
from docx import Document
from docx.shared import Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from iceib2027_word_layout_repair import repair
from iceib2027_word_layout_validate import linear_math,M

class WordLayoutTests(unittest.TestCase):
    def test_repair_does_not_drop_scientific_text_or_reduce_defined_type(self):
        with tempfile.TemporaryDirectory()as tmp:
            src=Path(tmp)/'original.docx';out=Path(tmp)/'fixed.docx'
            d=Document();d.styles['Normal'].font.size=Pt(12);d.add_paragraph('Example Brier 0.2479; benefit +0.980; p=0.0240.')
            for _ in range(6):
                e=OxmlElement('w:updateFields');e.set(qn('w:val'),'true');d.settings.element.append(e)
            grid=d.sections[0]._sectPr.find(qn('w:docGrid'));grid.set(qn('w:type'),'lines')
            before=d.paragraphs[0].text;size=d.styles['Normal'].font.size;d.save(src)
            repair(src,out);fixed=Document(out)
            self.assertEqual(fixed.paragraphs[0].text,before);self.assertEqual(fixed.styles['Normal'].font.size,size)
            self.assertEqual(len(fixed.settings.element.findall(qn('w:updateFields'))),1)
            self.assertEqual(fixed.sections[0]._sectPr.find(qn('w:docGrid')).get(qn('w:type')),'default')
            with zipfile.ZipFile(out)as z:
                a=E.fromstring(z.read('docProps/app.xml'));self.assertIsNone(a.find('{http://schemas.openxmlformats.org/officeDocument/2006/extended-properties}Pages'))

    def test_structured_equations_retain_fraction_and_delimiters(self):
        root=E.fromstring(('<m:oMath xmlns:m="'+M+'"><m:d><m:dPr><m:begChr m:val="["/><m:endChr m:val="]"/></m:dPr><m:e><m:f><m:num><m:r><m:t>a</m:t></m:r></m:num><m:den><m:r><m:t>b</m:t></m:r></m:den></m:f></m:e></m:d></m:oMath>').encode())
        self.assertEqual(linear_math(root),'[a/b]')

if __name__=='__main__':unittest.main()
