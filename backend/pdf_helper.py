
import sqlite3
from io import BytesIO
from datetime import date

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    KeepTogether
)

from pathlib import Path
import sqlite3

# Project root: asha_sakhi_v7.0
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Shared database used by both project sections
DB_PATH = (PROJECT_ROOT/ "backend"/ "asha_data.db")

def get_db_path(db_path=None):
    path = Path(db_path) if db_path else DB_PATH

    if not path.is_absolute():
        path = PROJECT_ROOT / path

    path = path.resolve()

    if not path.exists():
        raise FileNotFoundError(
            f"ASHA database not found: {path}"
        )

    return str(path)

# ============================================================
# COMMON PDF CONFIGURATION
# ============================================================

PRIMARY = colors.HexColor("#1F2937")
ACCENT = colors.HexColor("#E5E7EB")
TEXT_GREY = colors.HexColor("#555555")
SUCCESS = colors.HexColor("#15803D")
WARNING = colors.HexColor("#B45309")
DANGER = colors.HexColor("#B91C1C")

DB_FILE_PATH="D:\\rayan\\asha_sakhi_v7.0\\2-bits\backend\\asha_data.db"

styles = getSampleStyleSheet()

styles.add(ParagraphStyle(
    name="ProfileHeader",
    fontName="Helvetica-Bold",
    fontSize=17,
    textColor=colors.white,
    leading=21
))

styles.add(ParagraphStyle(
    name="ProfileSub",
    fontName="Helvetica",
    fontSize=9,
    textColor=colors.white,
    leading=12
))

styles.add(ParagraphStyle(
    name="SectionHeading",
    fontName="Helvetica-Bold",
    fontSize=9,
    textColor=PRIMARY,
    leading=12
))

styles.add(ParagraphStyle(
    name="FieldLabel",
    fontName="Helvetica-Bold",
    fontSize=8,
    textColor=TEXT_GREY,
    leading=11
))

styles.add(ParagraphStyle(
    name="FieldValue",
    fontName="Helvetica",
    fontSize=9,
    textColor=colors.HexColor("#111827"),
    leading=12,
    wordWrap="CJK"
))

styles.add(ParagraphStyle(
    name="FooterText",
    fontName="Helvetica",
    fontSize=7,
    textColor=TEXT_GREY,
    alignment=TA_CENTER
))


def safe_value(value):
    """Convert empty database values to '-'."""
    if value is None or str(value).strip() == "":
        return "-"
    return str(value)


def create_section(title):
    """Create a section heading."""
    table = Table(
        [[Paragraph(title.upper(), styles["SectionHeading"])]],
        colWidths=[170 * mm]
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), ACCENT),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))

    return table


def create_fields(fields):
    """
    fields = [
        ("Label 1", value1),
        ("Label 2", value2),
        ...
    ]

    Displays two fields per row.
    """

    data = []

    for i in range(0, len(fields), 2):

        row = []

        for j in range(2):
            if i + j < len(fields):
                label, value = fields[i + j]

                cell = [
                    Paragraph(label, styles["FieldLabel"]),
                    Spacer(1, 2),
                    Paragraph(safe_value(value), styles["FieldValue"])
                ]
            else:
                cell = ""

            row.append(cell)

        data.append(row)

    table = Table(
        data,
        colWidths=[85 * mm, 85 * mm],
        hAlign="LEFT"
    )

    table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LINEBELOW", (0, 0), (-1, -1), 0.3,
         colors.HexColor("#E5E7EB")),
    ]))

    return table


def create_profile_header(institute_name, subtitle, profile_id):

    data = [[
        [
            Paragraph(institute_name, styles["ProfileHeader"]),
            Paragraph(subtitle, styles["ProfileSub"])
        ],
        [
            Paragraph(
                f"Generated: {date.today().strftime('%d-%m-%Y')}",
                styles["ProfileSub"]
            ),
            Paragraph(
                f"Beneficiary ID: {safe_value(profile_id)}",
                styles["ProfileSub"]
            )
        ]
    ]]

    header = Table(
        data,
        colWidths=[115 * mm, 55 * mm]
    )

    header.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PRIMARY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (1, 0), (1, 0), "RIGHT"),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
    ]))

    return header


def create_profile_footer(canvas_obj, doc):

    canvas_obj.saveState()

    width, height = A4

    canvas_obj.setStrokeColor(ACCENT)
    canvas_obj.setLineWidth(1)

    canvas_obj.line(20 * mm, 17 * mm, width - 20 * mm, 17 * mm)

    canvas_obj.setFont("Helvetica", 7)
    canvas_obj.setFillColor(TEXT_GREY)

    canvas_obj.drawString(
        20 * mm, 11 * mm,
        "ASHA Sakhi - System Generated Health Record"
    )

    canvas_obj.drawRightString(
        width - 20 * mm, 11 * mm,
        f"Page {doc.page}"
    )

    canvas_obj.restoreState()


def build_profile_pdf(story, institute_name, subtitle, profile_id):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=15 * mm,
        bottomMargin=23 * mm
    )

    header = create_profile_header(
        institute_name, subtitle, profile_id
    )

    doc.build(
        [header, Spacer(1, 12)] + story,
        onFirstPage=create_profile_footer,
        onLaterPages=create_profile_footer
    )

    buffer.seek(0)

    return buffer


# ============================================================
# 1. CHILD PROFILE PDF
# ============================================================

def child_profile_pdf(
    beneficiary_id,
    db_path=DB_FILE_PATH,
    institute_name="ASHA SAKHI",
    institute_sub="Child Health Information Record"
):

    conn = sqlite3.connect(get_db_path(db_path))
    conn.row_factory = sqlite3.Row

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT *
            FROM children
            WHERE beneficiary_id = ?
            LIMIT 1
        """, (beneficiary_id,))

        row = cursor.fetchone()

        if not row:
            raise ValueError(
                f"No child found for beneficiary ID: {beneficiary_id}"
            )

        child = dict(row)

    finally:
        conn.close()

    story = []

    # Child name and basic information
    story.append(create_section("Child Information"))

    story.append(create_fields([
        ("Child Name", child.get("child_name")),
        ("Beneficiary ID", child.get("beneficiary_id")),
        ("Date of Birth", child.get("dob")),
        ("Age", child.get("age")),
        ("Gender", child.get("gender")),
        ("Blood Group", child.get("blood_grp")),
        ("Weight (kg)", child.get("weight")),
    ]))

    story.append(Spacer(1, 12))

    # Parent information
    story.append(create_section("Parent / Guardian Information"))

    story.append(create_fields([
        ("Father Name", child.get("father_name")),
        ("Mother Name", child.get("mother_name")),
    ]))

    story.append(Spacer(1, 12))

    # Vaccination information
    story.append(create_section("Vaccination Details"))

    story.append(create_fields([
        ("Vaccinations Taken", child.get("vacs_taken")),
        ("Vaccinations Due", child.get("vacs_due")),
        ("Next Vaccination Due", child.get("next_vac_n_due")),
    ]))

    story.append(Spacer(1, 12))

    # Follow-up
    story.append(create_section("Follow-up Information"))

    story.append(create_fields([
        ("Next Visit", child.get("next_visit")),
    ]))

    story.append(Spacer(1, 20))

    story.append(Paragraph(
        "This document contains information recorded in the "
        "ASHA Sakhi database. It is intended for beneficiary "
        "record-keeping and healthcare follow-up.",
        styles["FooterText"]
    ))

    return build_profile_pdf(
        story,
        institute_name,
        institute_sub,
        beneficiary_id
    )


# ============================================================
# 2. MOTHER / PREGNANCY PROFILE PDF
# ============================================================

def mother_profile_pdf(
    beneficiary_id,
    db_path=DB_FILE_PATH,
    institute_name="ASHA SAKHI",
    institute_sub="Maternal Health Information Record"
):

    conn = sqlite3.connect(get_db_path(db_path))
    conn.row_factory = sqlite3.Row

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT *
            FROM pregnancies
            WHERE beneficiary_id = ?
            LIMIT 1
        """, (beneficiary_id,))

        row = cursor.fetchone()

        if not row:
            raise ValueError(
                f"No pregnancy record found for beneficiary ID: "
                f"{beneficiary_id}"
            )

        mother = dict(row)

    finally:
        conn.close()

    story = []

    # Mother information
    story.append(create_section("Mother Information"))

    story.append(create_fields([
        ("Mother Name", mother.get("mother_name")),
        ("Beneficiary ID", mother.get("beneficiary_id")),
        ("Age", mother.get("age")),
        ("Date of Birth", mother.get("dob")),
        ("Mobile Number", mother.get("mobile")),
        ("Blood Group", mother.get("blood_grp")),
        ("Weight (kg)", mother.get("weight")),
    ]))

    story.append(Spacer(1, 12))

    # Pregnancy details
    story.append(create_section("Pregnancy Details"))

    story.append(create_fields([
        ("Pregnancy Week", mother.get("week")),
        ("Expected Delivery Date", mother.get("exp_dd")),
        ("Actual Delivery Date", mother.get("dd")),
        ("Pregnancy Status", mother.get("status")),
    ]))

    story.append(Spacer(1, 12))

    # Vaccination details
    story.append(create_section("Maternal Vaccination Details"))

    story.append(create_fields([
        ("Vaccinations Taken", mother.get("vacs_taken")),
        ("Vaccinations Due", mother.get("vac_due")),
        ("Next Vaccination Due", mother.get("next_vac_n_due")),
    ]))

    story.append(Spacer(1, 20))

    story.append(Paragraph(
        "This document contains maternal health information "
        "recorded in the ASHA Sakhi database. It is intended "
        "for record-keeping and healthcare follow-up.",
        styles["FooterText"]
    ))

    return build_profile_pdf(
        story,
        institute_name,
        institute_sub,
        beneficiary_id
    )


import sqlite3
import pandas as pd
from io import BytesIO
from datetime import date, datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    LongTable,
    TableStyle
)


# ============================================================
# COMMON FULL TABLE PDF GENERATOR
# ============================================================

def full_table_pdf(
    db_path,
    table_name,
    report_title,
    institute_name="ASHA SAKHI"
):
    """
    Generate a complete multi-page PDF of an SQLite table.

    Returns:
        BytesIO PDF buffer

    Features:
        - Fetches all records using Pandas DataFrame
        - Includes all database columns
        - Landscape A4 layout
        - Repeated table headers
        - Automatic page breaks
        - Wrapped cell text
        - Record count
    """

    allowed_tables = {
        "children",
        "home_records",
        "pregnancies",
        "visits"
    }

    if table_name not in allowed_tables:
        raise ValueError("Invalid report table")

    # --------------------------------------------------------
    # FETCH DATA USING PANDAS
    # --------------------------------------------------------

    conn = sqlite3.connect(get_db_path(db_path))

    try:
        df = pd.read_sql_query(
            f'SELECT * FROM "{table_name}"',
            conn
        )
    finally:
        conn.close()

    buffer = BytesIO()

    PAGE_WIDTH, PAGE_HEIGHT = landscape(A4)

    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=12 * mm,
        leftMargin=12 * mm,
        topMargin=15 * mm,
        bottomMargin=20 * mm
    )

    # --------------------------------------------------------
    # COLORS AND STYLES
    # --------------------------------------------------------

    PRIMARY = colors.HexColor("#1F2937")
    ACCENT = colors.HexColor("#E5E7EB")
    TEXT_GREY = colors.HexColor("#555555")
    WHITE = colors.white
    BORDER = colors.HexColor("#D1D5DB")

    title_style = ParagraphStyle(
        "TableTitle",
        fontName="Helvetica-Bold",
        fontSize=15,
        textColor=WHITE,
        leading=18
    )

    subtitle_style = ParagraphStyle(
        "TableSubtitle",
        fontName="Helvetica",
        fontSize=8,
        textColor=WHITE,
        leading=11
    )

    header_style = ParagraphStyle(
        "ColumnHeader",
        fontName="Helvetica-Bold",
        fontSize=6.5,
        textColor=WHITE,
        leading=8,
        alignment=1,
        wordWrap="CJK"
    )

    cell_style = ParagraphStyle(
        "TableCell",
        fontName="Helvetica",
        fontSize=6.5,
        textColor=colors.HexColor("#111827"),
        leading=8,
        wordWrap="CJK"
    )

    empty_style = ParagraphStyle(
        "EmptyMessage",
        fontName="Helvetica-Oblique",
        fontSize=10,
        textColor=TEXT_GREY,
        alignment=1
    )

    story = []

    # --------------------------------------------------------
    # HEADER
    # --------------------------------------------------------

    header_data = [[
        Paragraph(
            escape(institute_name),
            title_style
        ),
        Paragraph(
            f"Generated: {date.today().strftime('%d-%m-%Y')}",
            subtitle_style
        )
    ], [
        Paragraph(
            escape(report_title),
            subtitle_style
        ),
        Paragraph(
            f"Total Records: {len(df)}",
            subtitle_style
        )
    ]]

    header = Table(
        header_data,
        colWidths=[
            (PAGE_WIDTH - 24 * mm) * 0.65,
            (PAGE_WIDTH - 24 * mm) * 0.35
        ]
    )

    header.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PRIMARY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))

    story.append(header)
    story.append(Spacer(1, 12))

    # --------------------------------------------------------
    # TABLE DATA
    # --------------------------------------------------------

    if df.empty:

        story.append(Spacer(1, 35))
        story.append(Paragraph(
            "No records available in this table.",
            empty_style
        ))

    else:

        columns = list(df.columns)

        # Header row
        table_data = [
            [
                Paragraph(
                    escape(str(col).replace("_", " ").upper()),
                    header_style
                )
                for col in columns
            ]
        ]

        # Database records
        for _, row in df.iterrows():

            row_data = []

            for value in row:

                if pd.isna(value):
                    display_value = "-"
                elif isinstance(value, (datetime, date)):
                    display_value = value.strftime("%d-%m-%Y")
                else:
                    display_value = str(value)

                row_data.append(
                    Paragraph(
                        escape(display_value),
                        cell_style
                    )
                )

            table_data.append(row_data)

        # Equal column widths
        available_width = PAGE_WIDTH - 24 * mm
        col_width = available_width / len(columns)

        col_widths = [col_width] * len(columns)

        # LongTable automatically continues across pages
        report_table = LongTable(
            table_data,
            colWidths=col_widths,
            repeatRows=1,
            splitByRow=1,
            hAlign="LEFT"
        )

        report_table.setStyle(TableStyle([
            # Header
            ("BACKGROUND", (0, 0), (-1, 0), PRIMARY),
            ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),

            # Body
            ("BACKGROUND", (0, 1), (-1, -1), WHITE),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [WHITE, colors.HexColor("#F3F4F6")]),

            # Borders
            ("GRID", (0, 0), (-1, -1), 0.35, BORDER),

            # Alignment
            ("VALIGN", (0, 0), (-1, -1), "TOP"),

            # Padding
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))

        story.append(report_table)

    # --------------------------------------------------------
    # FOOTER
    # --------------------------------------------------------

    def footer(canvas_obj, doc_obj):

        canvas_obj.saveState()

        canvas_obj.setStrokeColor(ACCENT)
        canvas_obj.setLineWidth(1)

        canvas_obj.line(
            12 * mm,
            14 * mm,
            PAGE_WIDTH - 12 * mm,
            14 * mm
        )

        canvas_obj.setFont("Helvetica", 7)
        canvas_obj.setFillColor(TEXT_GREY)

        canvas_obj.drawString(
            12 * mm,
            8 * mm,
            "ASHA Sakhi - System Generated Report"
        )

        canvas_obj.drawRightString(
            PAGE_WIDTH - 12 * mm,
            8 * mm,
            f"Page {doc_obj.page}"
        )

        canvas_obj.restoreState()

    doc.build(
        story,
        onFirstPage=footer,
        onLaterPages=footer
    )

    buffer.seek(0)

    return buffer


# ============================================================
# 1. FULL CHILDREN REGISTER
# ============================================================

def children_full_table_pdf(
    db_path=DB_FILE_PATH,
    institute_name="ASHA SAKHI"
):

    return full_table_pdf(
        db_path=db_path,
        table_name="children",
        report_title="FULL CHILDREN REGISTER",
        institute_name=institute_name
    )


# ============================================================
# 2. FULL HOUSEHOLD REGISTER
# ============================================================

def home_records_full_table_pdf(
    db_path=DB_FILE_PATH,
    institute_name="ASHA SAKHI"
):

    return full_table_pdf(
        db_path=db_path,
        table_name="home_records",
        report_title="FULL HOUSEHOLD REGISTER",
        institute_name=institute_name
    )


# ============================================================
# 3. FULL PREGNANCY REGISTER
# ============================================================

def pregnancies_full_table_pdf(
    db_path=DB_FILE_PATH,
    institute_name="ASHA SAKHI"
):

    return full_table_pdf(
        db_path=db_path,
        table_name="pregnancies",
        report_title="FULL PREGNANCY REGISTER",
        institute_name=institute_name
    )


# ============================================================
# 4. FULL VISIT REGISTER
# ============================================================

def visits_full_table_pdf(
    db_path=DB_FILE_PATH,
    institute_name="ASHA SAKHI"
):

    return full_table_pdf(
        db_path=db_path,
        table_name="visits",
        report_title="FULL VISIT REGISTER",
        institute_name=institute_name
    )

import sqlite3
import pandas as pd

from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    LongTable,
    TableStyle
)


def children_vaccination_report_pdf(
    db_path=DB_FILE_PATH,
    institute_name="ASHA SAKHI"
):
    """
    Generates a complete vaccination report for all children.

    Sections:
        1. Vaccinations Taken
        2. Vaccinations Due
        3. Next Vaccination Due

    Source table: children
    """

    # --------------------------------------------------
    # 1. FETCH VACCINATION DATA
    # --------------------------------------------------

    conn = sqlite3.connect(get_db_path(db_path))

    try:
        df = pd.read_sql_query("""
            SELECT
                beneficiary_id,
                child_name,
                vacs_taken,
                vacs_due,
                next_vac_n_due
            FROM children
            ORDER BY child_name
        """, conn)

    finally:
        conn.close()

    # --------------------------------------------------
    # 2. HELPER FUNCTIONS
    # --------------------------------------------------

    def clean_value(value):
        """Convert database values into printable text."""

        if pd.isna(value):
            return "-"

        value = str(value).strip()

        if value.lower() in ("", "none", "null", "nan"):
            return "-"

        return value

    def has_vaccination_data(value):
        """Check whether a vaccination field contains data."""

        return clean_value(value) != "-"

    def make_paragraph(value, style):
        return Paragraph(
            escape(clean_value(value)),
            style
        )

    # --------------------------------------------------
    # 3. CREATE PDF
    # --------------------------------------------------

    buffer = BytesIO()

    page_width, page_height = landscape(A4)

    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=12 * mm,
        leftMargin=12 * mm,
        topMargin=17 * mm,
        bottomMargin=20 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "VaccinationTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=17,
        leading=21,
        textColor=colors.HexColor("#1F2937"),
        alignment=1,
        spaceAfter=5
    )

    subtitle_style = ParagraphStyle(
        "VaccinationSubtitle",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.HexColor("#64748B"),
        alignment=1,
        spaceAfter=12
    )

    section_style = ParagraphStyle(
        "VaccinationSection",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=15,
        textColor=colors.HexColor("#1F2937"),
        spaceBefore=12,
        spaceAfter=7
    )

    cell_style = ParagraphStyle(
        "VaccinationCell",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8,
        leading=10,
        wordWrap="CJK"
    )

    header_style = ParagraphStyle(
        "VaccinationHeader",
        parent=cell_style,
        fontName="Helvetica-Bold",
        textColor=colors.white
    )

    story = []

    # --------------------------------------------------
    # 4. REPORT HEADER
    # --------------------------------------------------

    story.append(
        Paragraph(escape(institute_name), title_style)
    )

    story.append(
        Paragraph(
            "COMPLETE CHILDREN VACCINATION REPORT",
            subtitle_style
        )
    )

    story.append(
        Paragraph(
            f"Generated on: {datetime.now().strftime('%d-%m-%Y %I:%M %p')}",
            subtitle_style
        )
    )

    total_children = len(df)

    taken_count = sum(
        has_vaccination_data(value)
        for value in df["vacs_taken"]
    )

    due_count = sum(
        has_vaccination_data(value)
        for value in df["vacs_due"]
    )

    next_due_count = sum(
        has_vaccination_data(value)
        for value in df["next_vac_n_due"]
    )

    # --------------------------------------------------
    # 5. SUMMARY TABLE
    # --------------------------------------------------

    story.append(
        Paragraph("Vaccination Summary", section_style)
    )

    summary_data = [
        [
            "Total Children",
            "Vaccinations Recorded",
            "Vaccinations Due",
            "Next Vaccination Scheduled"
        ],
        [
            str(total_children),
            str(taken_count),
            str(due_count),
            str(next_due_count)
        ]
    ]

    summary_table = Table(
        summary_data,
        colWidths=[65 * mm, 65 * mm, 65 * mm, 65 * mm]
    )

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F2937")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#F1F5F9")),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
    ]))

    story.append(summary_table)
    story.append(Spacer(1, 10))

    # --------------------------------------------------
    # 6. REUSABLE VACCINATION SECTION
    # --------------------------------------------------

    available_width = page_width - (24 * mm)

    column_widths = [
        35 * mm,
        55 * mm,
        available_width - (90 * mm)
    ]

    def add_vaccination_section(
        section_title,
        column_name,
        heading
    ):
        """
        Creates one DataFrame-based vaccination table.
        All children are included, even if the field is empty.
        """

        story.append(
            Paragraph(
                f"{section_title} ({total_children} children)",
                section_style
            )
        )

        # Select only the required columns from the main DataFrame.
        section_df = df[
            ["beneficiary_id", "child_name", column_name]
        ].copy()

        # Rename columns for display.
        section_df.columns = [
            "Beneficiary ID",
            "Child Name",
            heading
        ]

        # Prepare table header.
        table_data = [[
            make_paragraph("Beneficiary ID", header_style),
            make_paragraph("Child Name", header_style),
            make_paragraph(heading, header_style)
        ]]

        # Add every child.
        for _, row in section_df.iterrows():

            table_data.append([
                make_paragraph(row["Beneficiary ID"], cell_style),
                make_paragraph(row["Child Name"], cell_style),
                make_paragraph(row[heading], cell_style)
            ])

        vaccination_table = LongTable(
            table_data,
            colWidths=column_widths,
            repeatRows=1,
            splitByRow=1,
            hAlign="LEFT"
        )

        vaccination_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F2937")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

            ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD5E1")),

            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white,
                colors.HexColor("#F1F5F9")
            ]),

            ("VALIGN", (0, 0), (-1, -1), "TOP"),

            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5)
        ]))

        story.append(vaccination_table)
        story.append(Spacer(1, 10))

    # --------------------------------------------------
    # 7. THREE VACCINATION REPORT TABLES
    # --------------------------------------------------

    add_vaccination_section(
        section_title="1. VACCINATIONS TAKEN",
        column_name="vacs_taken",
        heading="Vaccinations Taken"
    )

    add_vaccination_section(
        section_title="2. VACCINATIONS DUE",
        column_name="vacs_due",
        heading="Vaccinations Due"
    )

    add_vaccination_section(
        section_title="3. NEXT VACCINATION DUE",
        column_name="next_vac_n_due",
        heading="Next Vaccination Due"
    )

    # --------------------------------------------------
    # 8. FOOTER
    # --------------------------------------------------

    def add_footer(canvas, document):
        canvas.saveState()

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748B"))

        canvas.drawString(
            12 * mm,
            10 * mm,
            "ASHA Sakhi | Children Vaccination Report"
        )

        canvas.drawRightString(
            page_width - 12 * mm,
            10 * mm,
            f"Page {document.page}"
        )

        canvas.restoreState()

    # --------------------------------------------------
    # 9. BUILD AND RETURN PDF
    # --------------------------------------------------

    doc.build(
        story,
        onFirstPage=add_footer,
        onLaterPages=add_footer
    )

    buffer.seek(0)

    return buffer

def mother_vaccination_report_pdf(
    db_path=DB_FILE_PATH,
    institute_name="ASHA SAKHI"
):
    """
    Generates a complete maternal vaccination report.

    Source table: pregnancies

    Sections:
        1. Vaccinations Taken
        2. Vaccinations Due
        3. Next Vaccination Due
    """

    # --------------------------------------------------
    # 1. FETCH DATA
    # --------------------------------------------------

    conn = sqlite3.connect(get_db_path(db_path))

    try:
        df = pd.read_sql_query("""
            SELECT
                beneficiary_id,
                mother_name,
                vacs_taken,
                vac_due,
                next_vac_n_due
            FROM pregnancies
            ORDER BY mother_name
        """, conn)

    finally:
        conn.close()

    # --------------------------------------------------
    # 2. HELPER FUNCTIONS
    # --------------------------------------------------

    def clean_value(value):

        if pd.isna(value):
            return "-"

        value = str(value).strip()

        if value.lower() in ("", "none", "null", "nan"):
            return "-"

        return value

    def has_vaccination_data(value):
        return clean_value(value) != "-"

    def make_paragraph(value, style):
        return Paragraph(
            escape(clean_value(value)),
            style
        )

    # --------------------------------------------------
    # 3. CREATE PDF
    # --------------------------------------------------

    buffer = BytesIO()

    page_width, page_height = landscape(A4)

    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=12 * mm,
        leftMargin=12 * mm,
        topMargin=17 * mm,
        bottomMargin=20 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "MotherVaccinationTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=17,
        leading=21,
        textColor=colors.HexColor("#1F2937"),
        alignment=1,
        spaceAfter=5
    )

    subtitle_style = ParagraphStyle(
        "MotherVaccinationSubtitle",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.HexColor("#64748B"),
        alignment=1,
        spaceAfter=12
    )

    section_style = ParagraphStyle(
        "MotherVaccinationSection",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=15,
        textColor=colors.HexColor("#1F2937"),
        spaceBefore=12,
        spaceAfter=7
    )

    cell_style = ParagraphStyle(
        "MotherVaccinationCell",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8,
        leading=10,
        wordWrap="CJK"
    )

    header_style = ParagraphStyle(
        "MotherVaccinationHeader",
        parent=cell_style,
        fontName="Helvetica-Bold",
        textColor=colors.white
    )

    story = []

    # --------------------------------------------------
    # 4. REPORT HEADER
    # --------------------------------------------------

    story.append(
        Paragraph(escape(institute_name), title_style)
    )

    story.append(
        Paragraph(
            "COMPLETE MOTHERS VACCINATION REPORT",
            subtitle_style
        )
    )

    story.append(
        Paragraph(
            f"Generated on: {datetime.now().strftime('%d-%m-%Y %I:%M %p')}",
            subtitle_style
        )
    )

    total_records = len(df)

    taken_count = sum(
        has_vaccination_data(value)
        for value in df["vacs_taken"]
    )

    due_count = sum(
        has_vaccination_data(value)
        for value in df["vac_due"]
    )

    next_due_count = sum(
        has_vaccination_data(value)
        for value in df["next_vac_n_due"]
    )

    # --------------------------------------------------
    # 5. SUMMARY TABLE
    # --------------------------------------------------

    story.append(
        Paragraph("Maternal Vaccination Summary", section_style)
    )

    summary_data = [
        [
            "Total Pregnancy Records",
            "Vaccinations Recorded",
            "Vaccinations Due",
            "Next Vaccination Scheduled"
        ],
        [
            str(total_records),
            str(taken_count),
            str(due_count),
            str(next_due_count)
        ]
    ]

    summary_table = Table(
        summary_data,
        colWidths=[65 * mm, 65 * mm, 65 * mm, 65 * mm]
    )

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F2937")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#F1F5F9")),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
    ]))

    story.append(summary_table)
    story.append(Spacer(1, 10))

    # --------------------------------------------------
    # 6. REUSABLE VACCINATION SECTION
    # --------------------------------------------------

    available_width = page_width - (24 * mm)

    column_widths = [
        35 * mm,
        55 * mm,
        available_width - (90 * mm)
    ]

    def add_vaccination_section(
        section_title,
        column_name,
        heading
    ):

        story.append(
            Paragraph(
                f"{section_title} ({total_records} records)",
                section_style
            )
        )

        section_df = df[
            ["beneficiary_id", "mother_name", column_name]
        ].copy()

        section_df.columns = [
            "Beneficiary ID",
            "Mother Name",
            heading
        ]

        table_data = [[
            make_paragraph("Beneficiary ID", header_style),
            make_paragraph("Mother Name", header_style),
            make_paragraph(heading, header_style)
        ]]

        for _, row in section_df.iterrows():

            table_data.append([
                make_paragraph(row["Beneficiary ID"], cell_style),
                make_paragraph(row["Mother Name"], cell_style),
                make_paragraph(row[heading], cell_style)
            ])

        vaccination_table = LongTable(
            table_data,
            colWidths=column_widths,
            repeatRows=1,
            splitByRow=1,
            hAlign="LEFT"
        )

        vaccination_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F2937")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD5E1")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white,
                colors.HexColor("#F1F5F9")
            ]),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5)
        ]))

        story.append(vaccination_table)
        story.append(Spacer(1, 10))

    # --------------------------------------------------
    # 7. THREE VACCINATION TABLES
    # --------------------------------------------------

    add_vaccination_section(
        "1. MATERNAL VACCINATIONS TAKEN",
        "vacs_taken",
        "Vaccinations Taken"
    )

    add_vaccination_section(
        "2. MATERNAL VACCINATIONS DUE",
        "vac_due",
        "Vaccinations Due"
    )

    add_vaccination_section(
        "3. NEXT MATERNAL VACCINATION DUE",
        "next_vac_n_due",
        "Next Vaccination Due"
    )

    # --------------------------------------------------
    # 8. FOOTER
    # --------------------------------------------------

    def add_footer(canvas, document):

        canvas.saveState()

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748B"))

        canvas.drawString(
            12 * mm,
            10 * mm,
            "ASHA Sakhi | Maternal Vaccination Report"
        )

        canvas.drawRightString(
            page_width - 12 * mm,
            10 * mm,
            f"Page {document.page}"
        )

        canvas.restoreState()

    # --------------------------------------------------
    # 9. BUILD PDF
    # --------------------------------------------------

    doc.build(
        story,
        onFirstPage=add_footer,
        onLaterPages=add_footer
    )

    buffer.seek(0)

    return buffer

def household_consolidated_profile_pdf(
    db_path=DB_FILE_PATH,
    beneficiary_id=None,
    institute_name="ASHA SAKHI"
):
    """
    Generates a consolidated household profile PDF.

    Main table:
        home_records

    Related tables:
        children
        pregnancies
        visits

    Includes:
        1. Household information
        2. All children records
        3. All pregnancy records
        4. Complete visit history
        5. Color-coded visit flags
    """

    import sqlite3

    from io import BytesIO
    from datetime import datetime
    from xml.sax.saxutils import escape

    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.units import mm
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        LongTable,
        TableStyle,
        PageBreak
    )

    # --------------------------------------------------
    # 1. VALIDATE BENEFICIARY ID
    # --------------------------------------------------

    if not beneficiary_id:
        raise ValueError("Beneficiary ID is required.")

    beneficiary_id = str(beneficiary_id).strip()

    if not beneficiary_id:
        raise ValueError("Invalid Beneficiary ID.")

    # --------------------------------------------------
    # 2. FETCH HOUSEHOLD AND RELATED RECORDS
    # --------------------------------------------------

    conn = sqlite3.connect(get_db_path(db_path))
    conn.row_factory = sqlite3.Row

    try:

        # Household information
        household = conn.execute("""
            SELECT *
            FROM home_records
            WHERE beneficiary_id = ?
            LIMIT 1
        """, (beneficiary_id,)).fetchone()

        if household is None:
            raise ValueError(
                f"No household found for beneficiary ID: {beneficiary_id}"
            )

        # All children belonging to this household
        children = conn.execute("""
            SELECT *
            FROM children
            WHERE beneficiary_id = ?
            ORDER BY child_name
        """, (beneficiary_id,)).fetchall()

        # All pregnancy records belonging to this household
        pregnancies = conn.execute("""
            SELECT *
            FROM pregnancies
            WHERE beneficiary_id = ?
            ORDER BY
                CASE
                    WHEN exp_dd IS NULL OR TRIM(exp_dd) = '' THEN 1
                    ELSE 0
                END,
                exp_dd
        """, (beneficiary_id,)).fetchall()

        # All visits belonging to this household
        visits = conn.execute("""
            SELECT *
            FROM visits
            WHERE beneficiary_id = ?
            ORDER BY
                CASE
                    WHEN COALESCE(visit_ts, due_date) IS NULL
                         OR TRIM(COALESCE(visit_ts, due_date)) = ''
                    THEN 1
                    ELSE 0
                END,
                COALESCE(visit_ts, due_date) DESC
        """, (beneficiary_id,)).fetchall()

    finally:
        conn.close()

    # --------------------------------------------------
    # 3. PDF CONFIGURATION
    # --------------------------------------------------

    buffer = BytesIO()

    page_width, page_height = landscape(A4)

    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=12 * mm,
        leftMargin=12 * mm,
        topMargin=17 * mm,
        bottomMargin=20 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "HouseholdTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#1F2937"),
        alignment=1,
        spaceAfter=5
    )

    subtitle_style = ParagraphStyle(
        "HouseholdSubtitle",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.HexColor("#64748B"),
        alignment=1,
        spaceAfter=12
    )

    section_style = ParagraphStyle(
        "HouseholdSection",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=15,
        textColor=colors.HexColor("#1F2937"),
        spaceBefore=12,
        spaceAfter=7
    )

    subheading_style = ParagraphStyle(
        "HouseholdSubheading",
        parent=styles["Heading3"],
        fontName="Helvetica-Bold",
        fontSize=9,
        textColor=colors.HexColor("#334155"),
        spaceBefore=7,
        spaceAfter=4
    )

    label_style = ParagraphStyle(
        "HouseholdLabel",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=10
    )

    value_style = ParagraphStyle(
        "HouseholdValue",
        parent=styles["Normal"],
        fontSize=8,
        leading=10,
        wordWrap="CJK"
    )

    header_style = ParagraphStyle(
        "HouseholdTableHeader",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7,
        leading=9,
        textColor=colors.white,
        wordWrap="CJK"
    )

    cell_style = ParagraphStyle(
        "HouseholdTableCell",
        parent=styles["Normal"],
        fontSize=7,
        leading=9,
        wordWrap="CJK"
    )

    story = []

    # --------------------------------------------------
    # 4. HELPER FUNCTIONS
    # --------------------------------------------------

    def clean_value(value):

        if value is None:
            return "-"

        value = str(value).strip()

        if value.lower() in ("", "none", "null", "nan"):
            return "-"

        return value

    def make_paragraph(value, style):
        return Paragraph(
            escape(clean_value(value)),
            style
        )

    def add_field_table(record):
        """
        Displays every column of a database record
        as a label/value table.
        """

        if not record:
            return

        data = []

        for key in record.keys():

            data.append([
                make_paragraph(key.replace("_", " ").title(), label_style),
                make_paragraph(record[key], value_style)
            ])

        field_table = Table(
            data,
            colWidths=[48 * mm, 210 * mm]
        )

        field_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E5E7EB")),
            ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD5E1")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5)
        ]))

        story.append(field_table)
        story.append(Spacer(1, 8))

    def add_record_section(title, records, empty_message):

        story.append(
            Paragraph(title, section_style)
        )

        if not records:
            story.append(
                Paragraph(empty_message, value_style)
            )
            story.append(Spacer(1, 8))
            return

        for index, record in enumerate(records, start=1):

            story.append(
                Paragraph(
                    f"Record {index}",
                    subheading_style
                )
            )

            add_field_table(record)

    # --------------------------------------------------
    # 5. VISIT FLAG COLORS
    # --------------------------------------------------

    flag_colors = {
        # Severe / highest priority
        "S": colors.HexColor("#FECACA"),
        "HS": colors.HexColor("#FECACA"),

        # High priority
        "H": colors.HexColor("#FED7AA"),
        "HIGH": colors.HexColor("#FED7AA"),

        # Medium-high priority
        "HM": colors.HexColor("#FDE68A"),

        # Medium priority
        "M": colors.HexColor("#FEF3C7"),
        "MEDIUM": colors.HexColor("#FEF3C7"),

        # Low-medium priority
        "LM": colors.HexColor("#D9F99D"),

        # Low priority
        "L": colors.HexColor("#BBF7D0"),
        "LOW": colors.HexColor("#BBF7D0"),

        # Normal
        "N": colors.HexColor("#DBEAFE"),
        "NORMAL": colors.HexColor("#DBEAFE"),

        # No flag
        "NONE": colors.HexColor("#F1F5F9")
    }

    def get_flag_color(flag):

        normalized = clean_value(flag).upper()

        return flag_colors.get(
            normalized,
            colors.HexColor("#F1F5F9")
        )

    # --------------------------------------------------
    # 6. REPORT HEADER
    # --------------------------------------------------

    story.append(
        Paragraph(
            escape(institute_name),
            title_style
        )
    )

    story.append(
        Paragraph(
            "CONSOLIDATED HOUSEHOLD PROFILE & VISIT HISTORY",
            subtitle_style
        )
    )

    story.append(
        Paragraph(
            f"Generated on: {datetime.now().strftime('%d-%m-%Y %I:%M %p')}",
            subtitle_style
        )
    )

    # --------------------------------------------------
    # 7. HOUSEHOLD SUMMARY
    # --------------------------------------------------

    story.append(
        Paragraph("1. HOUSEHOLD INFORMATION", section_style)
    )

    add_field_table(household)

    # --------------------------------------------------
    # 8. HOUSEHOLD SUMMARY COUNTS
    # --------------------------------------------------

    story.append(
        Paragraph("Household Activity Summary", section_style)
    )

    summary_data = [
        ["Children", "Pregnancy Records", "Total Visits"],
        [
            str(len(children)),
            str(len(pregnancies)),
            str(len(visits))
        ]
    ]

    summary_table = Table(
        summary_data,
        colWidths=[85 * mm, 85 * mm, 85 * mm]
    )

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F2937")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#F1F5F9")),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
    ]))

    story.append(summary_table)

    # --------------------------------------------------
    # 9. CHILDREN RECORDS
    # --------------------------------------------------

    add_record_section(
        "2. CHILDREN INFORMATION",
        children,
        "No children registered under this beneficiary ID."
    )

    # --------------------------------------------------
    # 10. PREGNANCY RECORDS
    # --------------------------------------------------

    add_record_section(
        "3. MATERNAL / PREGNANCY INFORMATION",
        pregnancies,
        "No pregnancy records found under this beneficiary ID."
    )

    # --------------------------------------------------
    # 11. VISIT HISTORY
    # --------------------------------------------------

    story.append(
        Paragraph("4. COMPLETE VISIT HISTORY", section_style)
    )

    if not visits:

        story.append(
            Paragraph(
                "No visits recorded for this household.",
                value_style
            )
        )

    else:

        # Display every existing visits table column.
        visit_columns = list(visits[0].keys())

        visit_table_data = [[
            make_paragraph(
                column.replace("_", " ").title(),
                header_style
            )
            for column in visit_columns
        ]]

        for visit in visits:

            visit_table_data.append([
                make_paragraph(visit[column], cell_style)
                for column in visit_columns
            ])

        # Divide available width equally between columns.
        available_width = page_width - (24 * mm)

        column_width = available_width / len(visit_columns)

        visit_table = LongTable(
            visit_table_data,
            colWidths=[column_width] * len(visit_columns),
            repeatRows=1,
            splitByRow=1,
            hAlign="LEFT"
        )

        table_style_commands = [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F2937")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD5E1")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5)
        ]

        # Color each visit row based on its flag.
        flag_index = (
            visit_columns.index("flag")
            if "flag" in visit_columns
            else None
        )

        if flag_index is not None:

            for row_number, visit in enumerate(visits, start=1):

                row_color = get_flag_color(
                    visit["flag"]
                )

                table_style_commands.append((
                    "BACKGROUND",
                    (0, row_number),
                    (-1, row_number),
                    row_color
                ))

        else:

            table_style_commands.append((
                "ROWBACKGROUNDS",
                (0, 1),
                (-1, -1),
                [
                    colors.white,
                    colors.HexColor("#F1F5F9")
                ]
            ))

        visit_table.setStyle(
            TableStyle(table_style_commands)
        )

        story.append(visit_table)

    # --------------------------------------------------
    # 12. VISIT FLAG LEGEND
    # --------------------------------------------------

    story.append(Spacer(1, 12))

    story.append(
        Paragraph("Visit Flag Colour Legend", section_style)
    )

    legend_items = [
        ("S / HS", "Severe / Highest priority"),
        ("H", "High"),
        ("HM", "High-medium"),
        ("M", "Medium"),
        ("LM", "Low-medium"),
        ("L", "Low"),
        ("N", "Normal"),
        ("NONE", "No flag")
    ]

    legend_data = []

    for flag, description in legend_items:

        legend_data.append([
            Paragraph(
                f"<b>{escape(flag)}</b>",
                cell_style
            ),
            Paragraph(
                escape(description),
                cell_style
            )
        ])

    legend_table = Table(
        legend_data,
        colWidths=[35 * mm, 75 * mm]
    )

    legend_commands = [
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD5E1")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5)
    ]

    for index, (flag, description) in enumerate(legend_items):

        legend_commands.append((
            "BACKGROUND",
            (0, index),
            (-1, index),
            get_flag_color(flag)
        ))

    legend_table.setStyle(
        TableStyle(legend_commands)
    )

    story.append(legend_table)

    # --------------------------------------------------
    # 13. FOOTER
    # --------------------------------------------------

    def add_footer(canvas, document):

        canvas.saveState()

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748B"))

        canvas.drawString(
            12 * mm,
            10 * mm,
            f"ASHA Sakhi | Household ID: {beneficiary_id}"
        )

        canvas.drawRightString(
            page_width - 12 * mm,
            10 * mm,
            f"Page {document.page}"
        )

        canvas.restoreState()

    # --------------------------------------------------
    # 14. BUILD PDF
    # --------------------------------------------------

    doc.build(
        story,
        onFirstPage=add_footer,
        onLaterPages=add_footer
    )

    buffer.seek(0)

    return buffer

def pregnancy_status_report_pdf(
    db_path=DB_FILE_PATH,
    status="ALL",
    institute_name="ASHA SAKHI"
):
    """
    Generates a filtered pregnancy report based on status.

    Source table: pregnancies

    status:
        ALL       -> All records
        Active    -> Active pregnancy records
        Delivered -> Delivered records
        Other     -> Any exact stored status
    """

    import sqlite3
    import pandas as pd

    from io import BytesIO
    from datetime import datetime
    from xml.sax.saxutils import escape

    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.units import mm
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        LongTable,
        TableStyle
    )

    # --------------------------------------------------
    # 1. VALIDATE FILTER
    # --------------------------------------------------

    if status is None or not str(status).strip():
        status = "ALL"

    status = str(status).strip()

    # --------------------------------------------------
    # 2. FETCH FILTERED DATA
    # --------------------------------------------------

    conn = sqlite3.connect(get_db_path(db_path))

    try:

        if status.upper() == "ALL":

            df = pd.read_sql_query("""
                SELECT *
                FROM pregnancies
                ORDER BY mother_name
            """, conn)

        else:

            df = pd.read_sql_query("""
                SELECT *
                FROM pregnancies
                WHERE LOWER(TRIM(COALESCE(status, ''))) = LOWER(?)
                ORDER BY mother_name
            """, conn, params=(status,))

    finally:
        conn.close()

    # --------------------------------------------------
    # 3. HELPER FUNCTIONS
    # --------------------------------------------------

    def clean_value(value):

        if pd.isna(value):
            return "-"

        value = str(value).strip()

        if value.lower() in ("", "none", "null", "nan"):
            return "-"

        return value

    def make_paragraph(value, style):

        return Paragraph(
            escape(clean_value(value)),
            style
        )

    # --------------------------------------------------
    # 4. PDF CONFIGURATION
    # --------------------------------------------------

    buffer = BytesIO()

    page_width, page_height = landscape(A4)

    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=12 * mm,
        leftMargin=12 * mm,
        topMargin=17 * mm,
        bottomMargin=20 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "PregnancyStatusTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=17,
        leading=21,
        textColor=colors.HexColor("#1F2937"),
        alignment=1,
        spaceAfter=5
    )

    subtitle_style = ParagraphStyle(
        "PregnancyStatusSubtitle",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.HexColor("#64748B"),
        alignment=1,
        spaceAfter=12
    )

    section_style = ParagraphStyle(
        "PregnancyStatusSection",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=11,
        textColor=colors.HexColor("#1F2937"),
        spaceBefore=10,
        spaceAfter=6
    )

    header_style = ParagraphStyle(
        "PregnancyStatusHeader",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7,
        leading=9,
        textColor=colors.white,
        wordWrap="CJK"
    )

    cell_style = ParagraphStyle(
        "PregnancyStatusCell",
        parent=styles["Normal"],
        fontSize=7,
        leading=9,
        wordWrap="CJK"
    )

    story = []

    # --------------------------------------------------
    # 5. REPORT HEADER
    # --------------------------------------------------

    story.append(
        Paragraph(
            escape(institute_name),
            title_style
        )
    )

    story.append(
        Paragraph(
            "PREGNANCY STATUS REPORT",
            subtitle_style
        )
    )

    story.append(
        Paragraph(
            f"Generated on: {datetime.now().strftime('%d-%m-%Y %I:%M %p')}",
            subtitle_style
        )
    )

    # --------------------------------------------------
    # 6. FILTER INFORMATION
    # --------------------------------------------------

    display_status = (
        "ALL STATUSES"
        if status.upper() == "ALL"
        else status
    )

    story.append(
        Paragraph(
            f"Filter Applied: <b>{escape(display_status)}</b>",
            section_style
        )
    )

    story.append(
        Paragraph(
            f"Total matching pregnancy records: <b>{len(df)}</b>",
            cell_style
        )
    )

    story.append(Spacer(1, 10))

    # --------------------------------------------------
    # 7. FULL TABLE
    # --------------------------------------------------

    if df.empty:

        story.append(
            Paragraph(
                "No pregnancy records found for the selected status.",
                cell_style
            )
        )

    else:

        columns = list(df.columns)

        table_data = [[
            make_paragraph(column.replace("_", " ").title(), header_style)
            for column in columns
        ]]

        for _, row in df.iterrows():

            table_data.append([
                make_paragraph(row[column], cell_style)
                for column in columns
            ])

        available_width = page_width - (24 * mm)

        column_width = available_width / len(columns)

        report_table = LongTable(
            table_data,
            colWidths=[column_width] * len(columns),
            repeatRows=1,
            splitByRow=1,
            hAlign="LEFT"
        )

        report_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F2937")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD5E1")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white,
                colors.HexColor("#F1F5F9")
            ]),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5)
        ]))

        story.append(report_table)

    # --------------------------------------------------
    # 8. FOOTER
    # --------------------------------------------------

    def add_footer(canvas, document):

        canvas.saveState()

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748B"))

        canvas.drawString(
            12 * mm,
            10 * mm,
            f"ASHA Sakhi | Pregnancy Status: {display_status}"
        )

        canvas.drawRightString(
            page_width - 12 * mm,
            10 * mm,
            f"Page {document.page}"
        )

        canvas.restoreState()

    # --------------------------------------------------
    # 9. BUILD PDF
    # --------------------------------------------------

    doc.build(
        story,
        onFirstPage=add_footer,
        onLaterPages=add_footer
    )

    buffer.seek(0)

    return buffer

def individual_visit_report_pdf(
    db_path=DB_FILE_PATH,
    visit_id=None,
    institute_name="ASHA SAKHI"
):
    import sqlite3
    from io import BytesIO
    from datetime import datetime
    from xml.sax.saxutils import escape

    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer,
        Table, TableStyle
    )

    if not visit_id or not str(visit_id).strip():
        raise ValueError("Visit ID is required.")

    visit_id = str(visit_id).strip()

    # Fetch visit
    conn = sqlite3.connect(get_db_path(db_path))
    conn.row_factory = sqlite3.Row

    try:
        visit = conn.execute("""
            SELECT *
            FROM visits
            WHERE id = ?
        """, (visit_id,)).fetchone()

    finally:
        conn.close()

    if visit is None:
        raise ValueError(f"No visit found with ID: {visit_id}")

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=20 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "VisitTitle",
        parent=styles["Title"],
        fontSize=18,
        textColor=colors.HexColor("#1F2937"),
        alignment=1,
        spaceAfter=6
    )

    subtitle_style = ParagraphStyle(
        "VisitSubtitle",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.HexColor("#64748B"),
        alignment=1,
        spaceAfter=12
    )

    label_style = ParagraphStyle(
        "VisitLabel",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9
    )

    value_style = ParagraphStyle(
        "VisitValue",
        parent=styles["Normal"],
        fontSize=9,
        leading=13,
        wordWrap="CJK"
    )

    def clean_value(value):
        if value is None:
            return "-"

        value = str(value).strip()

        if value.lower() in ("", "none", "null", "nan"):
            return "-"

        return value

    def get_flag_color(flag):
        flag = clean_value(flag).upper()

        flag_colors = {
            "S": "#FECACA",
            "HS": "#FECACA",
            "H": "#FED7AA",
            "HIGH": "#FED7AA",
            "HM": "#FDE68A",
            "M": "#FEF3C7",
            "MEDIUM": "#FEF3C7",
            "LM": "#D9F99D",
            "L": "#BBF7D0",
            "LOW": "#BBF7D0",
            "N": "#DBEAFE",
            "NORMAL": "#DBEAFE",
            "NONE": "#F1F5F9"
        }

        return colors.HexColor(
            flag_colors.get(flag, "#F1F5F9")
        )

    story = []

    story.append(
        Paragraph(escape(institute_name), title_style)
    )

    story.append(
        Paragraph("INDIVIDUAL VISIT REPORT", subtitle_style)
    )

    story.append(
        Paragraph(
            f"Generated on: {datetime.now().strftime('%d-%m-%Y %I:%M %p')}",
            subtitle_style
        )
    )

    story.append(Spacer(1, 8))

    story.append(
        Paragraph(
            f"<b>Visit ID:</b> {escape(visit_id)}",
            styles["Heading2"]
        )
    )

    story.append(Spacer(1, 10))

    # Display every field in the visits table.
    table_data = []

    for column in visit.keys():
        table_data.append([
            Paragraph(
                escape(column.replace("_", " ").title()),
                label_style
            ),
            Paragraph(
                escape(clean_value(visit[column])),
                value_style
            )
        ])

    details_table = Table(
        table_data,
        colWidths=[48 * mm, 120 * mm]
    )

    details_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E5E7EB")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
    ]))

    story.append(details_table)

    # Highlight the visit flag separately.
    flag = clean_value(visit["flag"])

    story.append(Spacer(1, 15))

    flag_table = Table(
        [[
            Paragraph(
                f"<b>VISIT FLAG: {escape(flag)}</b>",
                value_style
            )
        ]],
        colWidths=[168 * mm]
    )

    flag_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), get_flag_color(flag)),
        ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#94A3B8")),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10)
    ]))

    story.append(flag_table)

    def footer(canvas, document):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748B"))

        canvas.drawString(
            18 * mm,
            10 * mm,
            f"ASHA Sakhi | Visit ID: {visit_id}"
        )

        canvas.drawRightString(
            A4[0] - 18 * mm,
            10 * mm,
            f"Page {document.page}"
        )

        canvas.restoreState()

    doc.build(
        story,
        onFirstPage=footer,
        onLaterPages=footer
    )

    buffer.seek(0)
    return buffer

def test_all_pdf_reports(
    db_path=DB_FILE_PATH,
    output_dir="pdf_test_output"
):
    """
    Tests all 12 ASHA Sakhi PDF generation functions.

    - Uses existing SQLite records.
    - Does not modify the database.
    - Generates PDFs and saves them to output_dir.
    - Reports PASS / FAIL / SKIP.
    """

    import os
    import sqlite3
    import traceback

    from datetime import datetime

    os.makedirs(output_dir, exist_ok=True)

    results = []

    # --------------------------------------------------
    # 1. CHECK DATABASE
    # --------------------------------------------------

    if not os.path.exists(db_path):
        print(f"\nERROR: Database not found: {db_path}")
        return {
            "success": False,
            "results": [],
            "error": "Database file not found"
        }

    conn = sqlite3.connect(get_db_path(db_path))
    conn.row_factory = sqlite3.Row

    try:

        # Get sample child beneficiary ID
        child_record = conn.execute("""
            SELECT beneficiary_id
            FROM children
            WHERE beneficiary_id IS NOT NULL
              AND TRIM(beneficiary_id) != ''
            LIMIT 1
        """).fetchone()

        # Get sample mother beneficiary ID
        mother_record = conn.execute("""
            SELECT beneficiary_id
            FROM pregnancies
            WHERE beneficiary_id IS NOT NULL
              AND TRIM(beneficiary_id) != ''
            LIMIT 1
        """).fetchone()

        # Get sample household beneficiary ID
        household_record = conn.execute("""
            SELECT beneficiary_id
            FROM home_records
            WHERE beneficiary_id IS NOT NULL
              AND TRIM(beneficiary_id) != ''
            LIMIT 1
        """).fetchone()

        # Get sample visit ID
        visit_record = conn.execute("""
            SELECT id
            FROM visits
            WHERE id IS NOT NULL
              AND TRIM(id) != ''
            LIMIT 1
        """).fetchone()

        # Get an existing pregnancy status
        status_record = conn.execute("""
            SELECT status
            FROM pregnancies
            WHERE status IS NOT NULL
              AND TRIM(status) != ''
            LIMIT 1
        """).fetchone()

        # Get an existing visit flag
        flag_record = conn.execute("""
            SELECT flag
            FROM visits
            WHERE flag IS NOT NULL
              AND TRIM(flag) != ''
            LIMIT 1
        """).fetchone()

    except Exception as e:

        conn.close()

        print("\nDatabase inspection failed:")
        print(e)

        return {
            "success": False,
            "results": [],
            "error": str(e)
        }

    conn.close()

    # --------------------------------------------------
    # 2. EXTRACT SAMPLE VALUES
    # --------------------------------------------------

    child_id = (
        child_record["beneficiary_id"]
        if child_record else None
    )

    mother_id = (
        mother_record["beneficiary_id"]
        if mother_record else None
    )

    household_id = (
        household_record["beneficiary_id"]
        if household_record else None
    )

    visit_id = (
        visit_record["id"]
        if visit_record else None
    )

    pregnancy_status = (
        status_record["status"]
        if status_record else "ALL"
    )

    visit_flag = (
        flag_record["flag"]
        if flag_record else "ALL"
    )

    # --------------------------------------------------
    # 3. PRINT TEST INFORMATION
    # --------------------------------------------------

    print("\n" + "=" * 65)
    print("          ASHA SAKHI PDF GENERATION TEST")
    print("=" * 65)

    print(f"Database       : {db_path}")
    print(f"Output folder  : {output_dir}")
    print(f"Child ID       : {child_id}")
    print(f"Mother ID      : {mother_id}")
    print(f"Household ID   : {household_id}")
    print(f"Visit ID       : {visit_id}")
    print(f"Pregnancy status: {pregnancy_status}")
    print(f"Visit flag     : {visit_flag}")

    print("=" * 65)

    # --------------------------------------------------
    # 4. HELPER TO RUN EACH TEST
    # --------------------------------------------------

    def run_test(
        function_name,
        filename,
        kwargs=None,
        required_data=True
    ):

        kwargs = kwargs or {}

        print(f"\nTesting: {function_name}")

        function = globals().get(function_name)

        if function is None:

            results.append({
                "function": function_name,
                "status": "FAIL",
                "message": "Function not found in backend.py"
            })

            print("  FAIL - Function not found")
            return

        if not required_data:

            results.append({
                "function": function_name,
                "status": "SKIP",
                "message": "Required sample data not available"
            })

            print("  SKIP - Required sample data not available")
            return

        try:

            # Generate PDF
            pdf_buffer = function(**kwargs)

            # Extract PDF bytes
            if isinstance(pdf_buffer, bytes):

                pdf_bytes = pdf_buffer

            elif hasattr(pdf_buffer, "getvalue"):

                pdf_bytes = pdf_buffer.getvalue()

            elif hasattr(pdf_buffer, "read"):

                pdf_buffer.seek(0)
                pdf_bytes = pdf_buffer.read()

            else:

                raise TypeError(
                    "PDF function did not return bytes or a file-like object."
                )

            # Validate PDF header
            if not pdf_bytes.startswith(b"%PDF-"):

                raise ValueError(
                    "Returned data is not a valid PDF file."
                )

            # Save PDF
            output_path = os.path.join(
                output_dir,
                filename
            )

            with open(output_path, "wb") as file:
                file.write(pdf_bytes)

            file_size = len(pdf_bytes)

            results.append({
                "function": function_name,
                "status": "PASS",
                "file": output_path,
                "size_bytes": file_size
            })

            print("  PASS")
            print(f"  File: {output_path}")
            print(f"  Size: {file_size:,} bytes")

        except Exception as e:

            error_message = str(e)

            results.append({
                "function": function_name,
                "status": "FAIL",
                "message": error_message
            })

            print("  FAIL")
            print(f"  Error: {error_message}")

            print("\n  Traceback:")
            traceback.print_exc()

    # --------------------------------------------------
    # 5. INDIVIDUAL PROFILE REPORTS
    # --------------------------------------------------

    run_test(
        "child_profile_pdf",
        "01_child_profile.pdf",
        {
            "db_path": db_path,
            "beneficiary_id": child_id
        },
        required_data=child_id is not None
    )

    run_test(
        "mother_profile_pdf",
        "02_mother_profile.pdf",
        {
            "db_path": db_path,
            "beneficiary_id": mother_id
        },
        required_data=mother_id is not None
    )

    # --------------------------------------------------
    # 6. FULL TABLE REPORTS
    # --------------------------------------------------

    run_test(
        "children_full_table_pdf",
        "03_children_register.pdf",
        {"db_path": db_path}
    )

    run_test(
        "home_records_full_table_pdf",
        "04_household_register.pdf",
        {"db_path": db_path}
    )

    run_test(
        "pregnancies_full_table_pdf",
        "05_pregnancy_register.pdf",
        {"db_path": db_path}
    )

    run_test(
        "visits_full_table_pdf",
        "06_visit_register.pdf",
        {"db_path": db_path}
    )

    # --------------------------------------------------
    # 7. VACCINATION REPORTS
    # --------------------------------------------------

    run_test(
        "children_vaccination_report_pdf",
        "07_children_vaccination.pdf",
        {"db_path": db_path}
    )

    run_test(
        "mother_vaccination_report_pdf",
        "08_mother_vaccination.pdf",
        {"db_path": db_path}
    )

    # --------------------------------------------------
    # 8. CONSOLIDATED HOUSEHOLD REPORT
    # --------------------------------------------------

    run_test(
        "household_consolidated_profile_pdf",
        "09_consolidated_household.pdf",
        {
            "db_path": db_path,
            "beneficiary_id": household_id
        },
        required_data=household_id is not None
    )

    # --------------------------------------------------
    # 9. PREGNANCY STATUS REPORT
    # --------------------------------------------------

    status_filename = "".join(
        c if c.isalnum() or c in "-_" else "_"
        for c in str(pregnancy_status)
    )

    run_test(
        "pregnancy_status_report_pdf",
        f"10_pregnancy_status_{status_filename}.pdf",
        {
            "db_path": db_path,
            "status": pregnancy_status
        }
    )

    # --------------------------------------------------
    # 10. INDIVIDUAL VISIT REPORT
    # --------------------------------------------------

    run_test(
        "individual_visit_report_pdf",
        "11_individual_visit.pdf",
        {
            "db_path": db_path,
            "visit_id": visit_id
        },
        required_data=visit_id is not None
    )

    # --------------------------------------------------
    # 11. VISIT FLAG REPORT
    # --------------------------------------------------

    flag_filename = "".join(
        c if c.isalnum() or c in "-_" else "_"
        for c in str(visit_flag)
    )

    run_test(
        "visits_flag_report_pdf",
        f"12_visits_flag_{flag_filename}.pdf",
        {
            "db_path": db_path,
            "flag": visit_flag
        }
    )

    # --------------------------------------------------
    # 12. FINAL SUMMARY
    # --------------------------------------------------

    passed = sum(
        1 for result in results
        if result["status"] == "PASS"
    )

    failed = sum(
        1 for result in results
        if result["status"] == "FAIL"
    )

    skipped = sum(
        1 for result in results
        if result["status"] == "SKIP"
    )

    print("\n" + "=" * 65)
    print("                  FINAL TEST SUMMARY")
    print("=" * 65)

    print(f"Total tests : {len(results)}")
    print(f"Passed      : {passed}")
    print(f"Failed      : {failed}")
    print(f"Skipped     : {skipped}")

    print("-" * 65)

    for result in results:

        print(
            f"{result['status']:6} | "
            f"{result['function']}"
        )

        if result["status"] == "FAIL":
            print(f"         Error: {result['message']}")

    print("=" * 65)

    if failed == 0 and skipped == 0:

        print("ALL PDF REPORT TESTS PASSED!")

    elif failed == 0:

        print("TESTS COMPLETED WITH SOME SKIPPED REPORTS.")

    else:

        print("SOME PDF REPORTS FAILED. CHECK THE ERRORS ABOVE.")

    print(f"\nGenerated PDFs are in: {output_dir}")

    return {
        "total": len(results),
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "success": failed == 0 and skipped == 0,
        "results": results,
        "output_dir": output_dir
    }

import os
DB_PATH = r"D:\rayan\asha_sakhi_v7.0\2-bits\backend\asha_data.db"

print("Database exists:", os.path.isfile(DB_PATH))
print("Absolute path:", os.path.abspath(DB_PATH))

if not os.path.isfile(DB_PATH):
    raise FileNotFoundError(f"Database not found: {DB_PATH}")
"""
result = test_all_pdf_reports(
    db_path=DB_PATH,
    output_dir="pdf_test_output"
)

print("\n========== PDF TEST SUMMARY ==========")
print(result)
"""