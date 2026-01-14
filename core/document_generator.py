
import os
import io
from docx import Document
from docx.shared import Pt
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_LEFT
import config
from models.resume import Resume

class DocumentGenerator:
    def __init__(self, output_dir=None):
        self.output_dir = output_dir or config.Config.OUTPUT_DIR
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def generate_word(self, resume, filename="optimized_resume.docx"):
        doc = Document()
        content = resume.optimized_text or resume.raw_text
        for paragraph in content.split("\n"):
            paragraph = paragraph.strip()
            if not paragraph:
                continue
            if len(paragraph) < 50 and not paragraph.endswith(("。", ".", "！", "!")):
                doc.add_heading(paragraph, level=2)
            else:
                p = doc.add_paragraph(paragraph)
                p.paragraph_format.space_after = Pt(8)
                run = p.add_run(paragraph)
                run.font.name = "宋体"
                run.font.size = Pt(11)
        output = io.BytesIO()
        doc.save(output)
        output.seek(0)
        return output.read()

    def save_word(self, resume, filename="optimized_resume.docx"):
        content = self.generate_word(resume, filename)
        file_path = os.path.join(self.output_dir, filename)
        with open(file_path, "wb") as f:
            f.write(content)
        return file_path

    def _setup_chinese_fonts(self):
        font_name = "Helvetica"
        font_paths = [
            "C:/Windows/Fonts/simsun.ttc",
            "C:/Windows/Fonts/s/simhei.ttf",
        ]
        for font_path in font_paths:
            if os.path.exists(font_path):
                try:
                    pdfmetrics.registerFont(TTFont("ChineseFont", font_path))
                    return "ChineseFont"
                except:
                    pass
        return font_name

    def generate_pdf(self, resume, filename="optimized_resume.pdf"):
        output = io.BytesIO()
        doc = SimpleDocTemplate(output, pagesize=A4, rightMargin=50, leftMargin=50, topMargin=50, bottomMargin=30)
        font_name = self._setup_chinese_fonts()
        normal_style = ParagraphStyle("Normal", fontName=font_name, fontSize=11, leading=18, spaceAfter=8, alignment=TA_LEFT)
        heading_style = ParagraphStyle("Heading", fontName=font_name, fontSize=16, leading=24, spaceAfter=12, alignment=TA_LEFT)
        story = []
        content = resume.optimized_text or resume.raw_text
        for line in content.split("\n"):
            line = line.strip()
            if not line:
                story.append(Spacer(1, 0.15 * inch))
                continue
            if len(line) < 50 and not line.endswith(("。", ".", "！", "!")):
                clean = line[1:].strip() if line.startswith("#") else line
                story.append(Paragraph(clean, heading_style))
                story.append(Spacer(1, 0.1 * inch))
            else:
                story.append(Paragraph(line, normal_style))
                story.append(Spacer(1, 0.08 * inch))
        doc.build(story)
        output.seek(0)
        return output.read()

    def save_pdf(self, resume, filename="optimized_resume.pdf"):
        content = self.generate_pdf(resume, filename)
        file_path = os.path.join(self.output_dir, filename)
        with open(file_path, "wb") as f:
            f.write(content)
        return file_path

    def generate_comparison(self, original_resume, optimized_resume, output_format="word"):
        comparison_text = "# 简历优化对比报告\n"
        comparison_text += "## 原始简历\n"
        comparison_text += original_resume.raw_text + "\n\n"
        comparison_text += "---\n"
        comparison_text += "## 优化后简历\n"
        comparison_text += optimized_resume.optimized_text + "\n\n"
        comparison_text += "---\n"
        comparison_text += "## 优化建议\n"

        for i, suggestion in enumerate(optimized_resume.optimization_suggestions, 1):
            comparison_text += f"{i}. {suggestion}\n"

        temp_resume = Resume(optimized_text=comparison_text)
        if output_format.lower() == "pdf":
            return self.generate_pdf(temp_resume)
        else:
            return self.generate_word(temp_resume)
