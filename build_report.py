"""Build the formatted internship report from the cleaned dataset and saved charts."""

from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from data_analysis import DATASET_PATH, descriptive_statistics, load_and_clean_data, make_findings


PROJECT_DIR = Path(__file__).resolve().parent
REPORT_PATH = PROJECT_DIR / "Task_2_Hands_On_Data_Lab_Report.docx"


def add_bullets(document: Document, items: list[str]) -> None:
    for item in items:
        document.add_paragraph(item, style="List Bullet")


def add_caption(document: Document, text: str) -> None:
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run(text)
    run.italic = True
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(90, 100, 112)


def build_report() -> Path:
    clean, quality = load_and_clean_data(DATASET_PATH)
    stats = descriptive_statistics(clean)
    findings = make_findings(clean)
    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)

    styles = document.styles
    styles["Normal"].font.name = "Aptos"
    styles["Normal"]._element.rPr.rFonts.set(qn("w:eastAsia"), "Aptos")
    styles["Normal"].font.size = Pt(10)
    styles["Normal"].font.color.rgb = RGBColor(45, 55, 72)
    for style_name, size, color in [
        ("Title", 28, "17365D"),
        ("Heading 1", 18, "17365D"),
        ("Heading 2", 12, "2F5597"),
    ]:
        style = styles[style_name]
        style.font.name = "Aptos Display"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Aptos Display")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)

    header = section.header.paragraphs[0]
    header.text = "INTERNSHIP TASK 2  |  HANDS-ON DATA LAB"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    header.runs[0].font.size = Pt(8)
    header.runs[0].font.color.rgb = RGBColor(100, 116, 139)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run("Hands-On Data Lab  •  Page ").font.size = Pt(8)
    page_field = OxmlElement("w:fldSimple")
    page_field.set(qn("w:instr"), "PAGE")
    footer._p.append(page_field)

    cover = document.add_paragraph()
    cover.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cover.paragraph_format.space_before = Pt(105)
    run = cover.add_run("INTERNSHIP TASK 2")
    run.bold = True
    run.font.size = Pt(14)
    run.font.color.rgb = RGBColor(47, 85, 151)
    title = document.add_paragraph(style="Title")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_before = Pt(22)
    title.add_run("Hands-On Data Lab\nImplementation")
    subtitle = document.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.space_before = Pt(8)
    run = subtitle.add_run("Data Analysis Using Python")
    run.font.size = Pt(17)
    run.font.color.rgb = RGBColor(68, 114, 196)
    cover_info = document.add_paragraph()
    cover_info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cover_info.paragraph_format.space_before = Pt(40)
    cover_info.add_run("A practical study of student performance data\n\n")
    cover_info.add_run("Prepared for internship submission\n")
    cover_info.add_run(date.today().strftime("%B %Y"))
    document.add_page_break()

    document.add_heading("1. Introduction", level=1)
    document.add_paragraph(
        "This project demonstrates a complete, beginner-friendly data-science workflow using a student-performance "
        "dataset. The analysis moves from loading and inspecting a CSV file through data manipulation, cleaning, "
        "descriptive statistics, visualization, and clear interpretation of the results."
    )

    document.add_heading("2. Objective", level=1)
    document.add_paragraph(
        "The objective is to apply Python, Pandas, NumPy, and Matplotlib to practical data work: identify data quality "
        "issues, prepare trustworthy analysis data, calculate summary measures, and communicate patterns with charts "
        "and plain-English findings."
    )

    document.add_heading("3. Tools and technologies", level=1)
    add_bullets(
        document,
        [
            "Python 3.10 or later for the analysis workflow.",
            "Pandas for loading, transforming, grouping, and cleaning tabular data.",
            "NumPy for numerical statistics and reproducible sample generation.",
            "Matplotlib for five saved data visualizations.",
            "Jupyter Notebook and VS Code for interactive exploration and development.",
            "python-docx for generating this formatted report.",
        ],
    )

    document.add_heading("4. Environment setup", level=1)
    document.add_paragraph(
        "From a terminal opened in the project folder, install the listed dependencies and run the analysis:"
    )
    for command in [
        "python -m venv .venv",
        r".\.venv\Scripts\Activate.ps1",
        "python -m pip install -r requirements.txt",
        "python data_analysis.py",
        "python build_report.py",
    ]:
        paragraph = document.add_paragraph()
        paragraph.paragraph_format.left_indent = Inches(0.25)
        run = paragraph.add_run(command)
        run.font.name = "Consolas"
        run.font.size = Pt(9)
    document.add_paragraph("Open Hands_On_Data_Lab.ipynb in VS Code or Jupyter to rerun the documented, cell-by-cell analysis.")

    document.add_heading("5. Dataset description", level=1)
    document.add_paragraph(
        f"The included dataset.csv contains {quality['raw_shape'][0]} raw rows and {quality['raw_shape'][1]} columns, "
        "representing 120 unique student records plus three deliberately repeated rows. Fields are student_name, "
        "gender, department, attendance_percent, marks, study_hours_per_week, and grade. A few numeric entries are "
        "intentionally blank to demonstrate handling missing data."
    )
    document.add_paragraph(
        "The grade scale is A (85–100), B (75–<85), C (65–<75), D (50–<65), and F (<50). The sample is generated "
        "locally with a fixed random seed; no paid API or external data source is required."
    )

    document.add_heading("6. Data manipulation performed", level=1)
    add_bullets(
        document,
        [
            "Selected student name, department, marks, and grade for focused inspection.",
            "Filtered students with marks of at least 80 and sorted them by marks in descending order.",
            "Grouped students by department and calculated group sizes, average marks, and average attendance.",
            "Created weekly study-hour bands to compare average marks across ranges.",
            "Calculated new grade values from cleaned marks using the documented grade boundaries.",
        ],
    )

    document.add_heading("7. Data cleaning", level=1)
    document.add_paragraph(
        f"The raw file contained {quality['duplicate_rows']} exact duplicate rows and "
        f"{int(quality['missing_before'].sum())} blank cells across its columns. Duplicate records were removed before "
        "imputation. Missing attendance, marks, and study-hour values were filled using each numeric column's median. "
        "Numeric types were validated, percentages and marks were constrained to 0–100, and grades were recalculated "
        "from marks."
    )
    document.add_paragraph(
        f"The final analysis table has {quality['clean_shape'][0]} rows and {quality['clean_shape'][1]} columns, "
        f"with {int(quality['missing_after'].sum())} remaining missing values and "
        f"{quality['duplicates_after']} duplicates."
    )

    document.add_heading("8. Statistical analysis", level=1)
    document.add_paragraph(
        "Mean, median, mode, minimum, maximum, sample standard deviation, and sample variance were calculated for "
        "attendance, marks, and weekly study hours. Standard deviation is reported in the original units; sample "
        "variance uses squared units."
    )
    table = document.add_table(rows=1, cols=8)
    table.style = "Light Shading Accent 1"
    headers = [
        ("Measure", None),
        ("Mean", "Mean"),
        ("Median", "Median"),
        ("Mode", "Mode"),
        ("Minimum", "Minimum"),
        ("Maximum", "Maximum"),
        ("Std. dev.", "Standard deviation"),
        ("Variance", "Variance"),
    ]
    for cell, (label, _) in zip(table.rows[0].cells, headers):
        cell.text = label
    for metric, row in stats.iterrows():
        cells = table.add_row().cells
        values = [metric, *[f"{row[key]:.2f}" for _, key in headers[1:]]]
        for cell, value in zip(cells, values):
            cell.text = value
    for row in table.rows:
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(8)

    document.add_paragraph(
        f"Interpretation: the cleaned dataset's average mark is {clean['marks'].mean():.1f}/100 and its median is "
        f"{clean['marks'].median():.1f}. The sample standard deviation of marks is {clean['marks'].std():.1f} points, "
        "which describes the spread of scores around the mean."
    )

    document.add_page_break()
    document.add_heading("9. Graphs and visualizations", level=1)
    document.add_paragraph(
        "The following Matplotlib figures are generated from the cleaned dataset and saved as PNG files in charts/."
    )
    chart_descriptions = [
        ("bar_chart.png", "Figure 1. Average marks by department."),
        ("histogram.png", "Figure 2. Distribution of student marks."),
        ("pie_chart.png", "Figure 3. Share of students in each department."),
        ("line_chart.png", "Figure 4. Average marks across weekly study-hour bands."),
        ("scatter_plot.png", "Figure 5. Study hours compared with marks, colored by department."),
    ]
    for index, (filename, caption) in enumerate(chart_descriptions):
        chart_path = PROJECT_DIR / "charts" / filename
        if not chart_path.exists():
            raise FileNotFoundError(f"Required chart is missing: {chart_path}")
        document.add_picture(str(chart_path), width=Inches(5.9))
        add_caption(document, caption)
        if index in (1, 3):
            document.add_page_break()

    document.add_heading("10. Findings", level=1)
    add_bullets(document, findings)
    document.add_paragraph(
        "The observed correlations and group averages are descriptive patterns in this sample. They do not prove that "
        "study time, attendance, or department causes a particular score."
    )

    document.add_heading("11. Conclusion", level=1)
    document.add_paragraph(
        "The project delivers a repeatable workflow from raw student data to a validated analysis table, descriptive "
        "summaries, five visualizations, and accessible findings. Combining Pandas, NumPy, Matplotlib, and a documented "
        "notebook makes the work suitable for further exploration and beginner-level data-science practice."
    )

    document.save(REPORT_PATH)
    return REPORT_PATH


if __name__ == "__main__":
    report_path = build_report()
    print(f"Saved report: {report_path} ({report_path.stat().st_size:,} bytes)")
