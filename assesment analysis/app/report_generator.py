# app/report_generator.py
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference
from io import BytesIO
from typing import Dict, Any
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib import colors
from datetime import datetime
import io

class ReportExporter:
    """
    Exports Assessment, Student, or College reports into
    Excel or PDF with polished formatting, charts, summaries, and AI insights.
    """

    def __init__(self, report: Dict[str, Any]):
        self.report = report
        self.title = report.get("assessment") or report.get("student") or report.get("college") or "Report"
        self.generated_on = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")

    # --------------------------
    # Excel Export
    # --------------------------
    def to_excel(self) -> BytesIO:
        wb = Workbook()
        ws = wb.active
        ws.title = "Overview"

        # Title
        ws.merge_cells("A1:D1")
        ws["A1"] = f"{self.title} Report"
        ws["A1"].font = Font(bold=True, size=14, color="1F497D")
        ws["A1"].alignment = Alignment(horizontal="center")

        # Timestamp
        ws.append([])
        ws.append(["Generated on", self.generated_on])

        # Add scalar fields
        for key, value in self.report.items():
            if not isinstance(value, (dict, list)):
                ws.append([key, value])

        # Add dict sheets
        for key, value in self.report.items():
            if isinstance(value, dict) and value:
                self._add_dict_sheet(wb, key, value)
            elif isinstance(value, list) and value:
                self._add_list_sheet(wb, key, value)

        # AI Summary
        if ai_summary := self.report.get("ai_summary"):
            ws_ai = wb.create_sheet(title="AI Summary")
            ws_ai.append(["AI-Generated Insights"])
            ws_ai["A1"].font = Font(bold=True, size=12, color="1F497D")
            for point in ai_summary.split(". "):
                if point.strip():
                    ws_ai.append([f"• {point.strip()}"])

        # Auto-adjust column widths
        for ws in wb.worksheets:
            for col in ws.columns:
                max_len = max(len(str(cell.value)) if cell.value else 0 for cell in col)
                ws.column_dimensions[get_column_letter(col[0].column)].width = min(max_len + 2, 40)
            ws.freeze_panes = "A3"

        # Remove default sheet
        if "Sheet" in wb.sheetnames:
            wb.remove(wb["Sheet"])

        bio = BytesIO()
        wb.save(bio)
        bio.seek(0)
        return bio

    def _add_dict_sheet(self, wb, title: str, data: Dict[str, Any]):
        ws = wb.create_sheet(title=title[:30])
        ws.append(["Key", "Value"])
        for k, v in data.items():
            ws.append([k, v])

        # Add Bar Chart if numeric
        if all(isinstance(v, (int, float)) for v in data.values()):
            chart = BarChart()
            values = Reference(ws, min_col=2, min_row=2, max_row=len(data)+1)
            cats = Reference(ws, min_col=1, min_row=2, max_row=len(data)+1)
            chart.add_data(values, titles_from_data=False)
            chart.set_categories(cats)
            chart.title = f"{title} Chart"
            ws.add_chart(chart, "D2")

    def _add_list_sheet(self, wb, title: str, rows: list):
        ws = wb.create_sheet(title=title[:30])
        headers = list(rows[0].keys())
        ws.append(headers)
        for row in rows:
            ws.append([row.get(h, "") for h in headers])

        # Highlight low scores
        if "score" in headers:
            col_idx = headers.index("score") + 1
            for r in range(2, len(rows) + 2):
                cell = ws.cell(row=r, column=col_idx)
                if isinstance(cell.value, (int, float)) and cell.value < 50:
                    cell.fill = PatternFill(start_color="FFC7CE", fill_type="solid")

    # --------------------------
    # PDF Export
    # --------------------------
    def _draw_chart(self, data: Dict[str, float], title: str) -> BytesIO:
        if not data:
            return None
        buf = io.BytesIO()
        plt.figure(figsize=(6, 3))
        plt.bar(list(data.keys()), list(data.values()), color="skyblue")
        plt.title(title)
        plt.xticks(rotation=30, ha="right")
        plt.tight_layout()
        plt.savefig(buf, format="png")
        plt.close()
        buf.seek(0)
        return buf

    def _write_wrapped_text(self, c, text: str, x: int, y: int, width: int, font="Helvetica", size=11, leading=14):
        c.setFont(font, size)
        text_obj = c.beginText(x, y)
        text_obj.setLeading(leading)
        for line in text.split(". "):
            text_obj.textLine(line.strip())
        c.drawText(text_obj)
        return text_obj.getY()

    def to_pdf(self) -> BytesIO:
        bio = BytesIO()
        c = canvas.Canvas(bio, pagesize=A4)
        width, height = A4
        margin = 50
        y_pos = height - margin

        # Title
        c.setFont("Helvetica-Bold", 16)
        c.drawString(margin, y_pos, f"{self.title} Report")
        y_pos -= 30

        # Timestamp
        c.setFont("Helvetica-Oblique", 9)
        c.drawString(margin, y_pos, f"Generated on {self.generated_on}")
        y_pos -= 20

        # Overall metrics
        overall = self.report.get("overall_metrics") or self.report.get("section_scores") or {}
        if overall:
            c.setFont("Helvetica-Bold", 12)
            c.drawString(margin, y_pos, "Overall Metrics:")
            y_pos -= 20
            c.setFont("Helvetica", 11)
            for k, v in overall.items():
                c.drawString(margin + 20, y_pos, f"{k}: {v}")
                y_pos -= 16

        # Weak areas
        skill_gaps = self.report.get("skill_gaps") or self.report.get("weaknesses") or []
        if skill_gaps:
            c.setFont("Helvetica-Bold", 12)
            c.drawString(margin, y_pos, "Weak Areas:")
            y_pos -= 20
            for gap in skill_gaps:
                c.setFont("Helvetica", 11)
                c.drawString(margin + 20, y_pos, f"- {gap}")
                y_pos -= 14

        # Charts
        charts_to_plot = [
            ("Section Performance", self.report.get("section_analysis")),
            ("Topic Performance", self.report.get("topic_analysis"))
        ]

        for label, data in charts_to_plot:
            if data:
                # Flatten nested dicts for charts
                flat_data = {}
                for k, v in data.items():
                    if isinstance(v, dict) and "accuracy" in v:
                        flat_data[k] = v["accuracy"]
                    elif isinstance(v, (int, float)):
                        flat_data[k] = v
                if flat_data:
                    chart_buf = self._draw_chart(flat_data, label)
                    if chart_buf:
                        c.drawImage(ImageReader(chart_buf), margin, y_pos - 180, width=500, height=150)
                        y_pos -= 200

        # Trend chart (Assessment only)
        if trends := self.report.get("trend_analysis"):
            x = [t.get("assessment", "") for t in trends]
            y = [t.get("avg_score", 0) for t in trends]
            if x and y:
                chart_buf = self._draw_chart(dict(zip(x, y)), "Trend Analysis")
                if chart_buf:
                    c.drawImage(ImageReader(chart_buf), margin, y_pos - 180, width=500, height=150)
                    y_pos -= 200

        # Executive summary
        if summary := self.report.get("executive_summary", ""):
            c.setFont("Helvetica-Bold", 12)
            c.drawString(margin, y_pos, "Executive Summary:")
            y_pos -= 20
            y_pos = self._write_wrapped_text(c, summary, margin, y_pos, width - 2*margin)

        # AI Insights
        if ai_summary := self.report.get("ai_summary", ""):
            c.setFont("Helvetica-Bold", 12)
            c.drawString(margin, y_pos, "AI Insights:")
            y_pos -= 20
            y_pos = self._write_wrapped_text(c, ai_summary, margin, y_pos, width - 2*margin, font="Helvetica-Oblique")

        # Footer
        c.setFont("Helvetica-Oblique", 9)
        c.setFillColor(colors.grey)
        c.drawString(margin, 20, f"Generated by Enterprise Assessment Analytics | {self.generated_on}")

        c.save()
        bio.seek(0)
        return bio

    # --------------------------
    # Unified Export
    # --------------------------
    def export(self, fmt: str = "excel") -> BytesIO:
        if fmt == "excel":
            return self.to_excel()
        elif fmt == "pdf":
            return self.to_pdf()
        else:
            raise ValueError("Unsupported format. Use 'excel' or 'pdf'.")
