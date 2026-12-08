
import re
import os
from dataclasses import dataclass, asdict
from typing import Optional

UNIT_RE = (
    r"(kWh|MWh|GWh|GJ|TJ|tCO2e|tCO2|kgCO2e|kL|KL|m3|kg|"
    r"tonnes?|MT|%|INR|crore|lakh|litres?)"
)

NUM_RE = r"-?\d[\d,]*\.?\d*"

YEAR_RE = re.compile(
    r"(?:FY\s?)?(20\d\d)(?:\s?[-–/]\s?(\d{2,4}))?",
    re.I
)


@dataclass
class Metric:
    label: str
    value: Optional[float]
    unit: Optional[str]
    year: Optional[str]
    facility: Optional[str]
    source_file: str
    location: str
    confidence: float
    method: str
    hidden: bool = False
    raw: str = ""
    boundary: Optional[str] = None

    def dict(self):
        return asdict(self)


def _num(s):
    try:
        return float(str(s).replace(",", ""))
    except Exception:
        return None


def _year(text):
    m = YEAR_RE.search(text or "")

    if not m:
        return None

    if m.group(2):
        return f"FY{m.group(1)}-{m.group(2)[-2:]}"

    return m.group(1)


def _detect_boundary(text):
    """
    Detect reporting boundary only when one boundary is identifiable.
    If both occur in the same text, return None.
    """
    text = (text or "").lower()

    standalone = bool(re.search(r"\bstandalone\b", text))
    consolidated = bool(re.search(r"\bconsolidated\b", text))

    if standalone and not consolidated:
        return "Standalone"

    if consolidated and not standalone:
        return "Consolidated"

    return None


def _table_column_boundaries(table):
    """
    Identify Standalone and Consolidated column groups
    from multi-row PDF table headers.
    """
    result = {}

    if not table:
        return result

    max_cols = max(len(row) for row in table)

    for row in table[:4]:
        current = None
        found_boundary = False

        for col in range(max_cols):
            cell = row[col] if col < len(row) else ""
            cell = str(cell or "").strip().lower()

            if "standalone" in cell and "consolidated" not in cell:
                current = "Standalone"
                found_boundary = True

            elif "consolidated" in cell and "standalone" not in cell:
                current = "Consolidated"
                found_boundary = True

            if found_boundary and current:
                result[col] = current

    return result


def _from_line(
    line,
    src,
    loc,
    method,
    conf,
    year_hint=None,
    facility=None,
    boundary=None
):
    out = []

    pattern = (
        rf"\s*(.{{4,120}}?)[\s:\-–|]+"
        rf"({NUM_RE})\s*{UNIT_RE}?\b"
    )

    m = re.match(pattern, line)

    if m:
        value = _num(m.group(2))

        if value is not None:
            out.append(
                Metric(
                    m.group(1).strip(),
                    value,
                    m.group(3),
                    _year(line) or year_hint,
                    facility,
                    src,
                    loc,
                    conf,
                    method,
                    raw=line.strip(),
                    boundary=boundary or _detect_boundary(line)
                )
            )

    return out


def _ocr_page(path, idx):
    try:
        import fitz
        import pytesseract
        import io
        from PIL import Image

        with fitz.open(path) as document:
            pix = document[idx].get_pixmap(dpi=200)

        return pytesseract.image_to_string(
            Image.open(io.BytesIO(pix.tobytes("png")))
        )

    except Exception:
        return ""


FY_HDR = re.compile(
    r"FY\s?(20\d\d)\s*[-–]\s*(\d{2,4})",
    re.I
)

NUM_TOKEN = re.compile(
    r"^-?\(?\d[\d,]*\.?\d*\)?%?$"
)

PLACEHOLDERS = {
    "-", "–", "—", "N/A", "NA", "n/a", "Nil", "nil"
}

UNIT_WORDS = re.compile(
    r"(Megajoule|Gigajoule|Joules?|GJ|kWh|MWh|"
    r"kilolit(?:re|er)s?|KL|kL|metric tonnes?|tonnes?|"
    r"tCO\s?e|tCO2e|kgCO\s?e/\S+|%)\s*$",
    re.I
)


def _hdr_years(line):
    return [
        "FY%s-%s" % (a, b[-2:])
        for a, b in FY_HDR.findall(line)
    ]


def _tok_val(token):
    token = token.strip()

    if token in PLACEHOLDERS:
        return "skip"

    if NUM_TOKEN.match(token):
        negative = token.startswith("(") and token.endswith(")")

        value = _num(token.strip("()%"))

        if value is None:
            return None

        return -value if negative else value

    return None


def _parse_row_line(
    line,
    src,
    loc,
    method,
    conf,
    years,
    boundary=None
):
    if not years:
        return []

    tokens = line.split()
    values = []

    while tokens and len(values) < len(years):
        value = _tok_val(tokens[-1])

        if value is None:
            break

        values.append(value)
        tokens.pop()

    values.reverse()

    label = " ".join(tokens).strip()

    if (
        len(values) != len(years)
        or len(re.findall(r"[A-Za-z]", label)) < 4
    ):
        return []

    unit_match = UNIT_WORDS.search(label)

    unit = (
        re.sub(r"\s+", "", unit_match.group(1)).replace("COe", "CO2e")
        if unit_match
        else None
    )

    detected_boundary = boundary or _detect_boundary(line)

    output = []

    for index, value in enumerate(values):
        if value == "skip":
            continue

        output.append(
            Metric(
                label,
                float(value),
                unit,
                years[index],
                None,
                src,
                loc,
                conf,
                method,
                raw=line.strip(),
                boundary=detected_boundary
            )
        )

    return output


def extract_pdf(path, ocr_if_empty=True):
    import pdfplumber

    src = os.path.basename(path)
    results = []
    state = {"years": []}

    with pdfplumber.open(path) as pdf:
        for page_number, page in enumerate(pdf.pages, 1):

            text = page.extract_text() or ""

            method = "pdf_text"
            confidence = 0.7

            if len(text.strip()) < 30 and ocr_if_empty:
                text = _ocr_page(path, page_number - 1)
                method = "ocr"
                confidence = 0.5

            page_year = _year(text)

            tables = page.extract_tables() or []

            for table_number, table in enumerate(tables, 1):

                if not table or len(table) < 2:
                    continue

                column_boundaries = _table_column_boundaries(table)

                for row_number, row in enumerate(table[1:], 1):

                    cells = [
                        str(cell or "").strip()
                        for cell in row
                    ]

                    if not cells or not cells[0]:
                        continue

                    for col_number, cell in enumerate(cells[1:], 1):

                        match = re.fullmatch(
                            rf"({NUM_RE})\s*{UNIT_RE}?",
                            cell
                        )

                        if not match:
                            continue

                        value = _num(match.group(1))

                        if value is None:
                            continue

                        actual_col = col_number

                        header = (
                            table[0]
                            if table
                            else []
                        )

                        header_text = (
                            str(header[actual_col] or "")
                            if actual_col < len(header)
                            else ""
                        )

                        year = _year(header_text) or page_year

                        boundary = column_boundaries.get(actual_col)

                        if boundary is None:
                            boundary = _detect_boundary(
                                " ".join(
                                    str(c or "")
                                    for c in table[:3]
                                )
                            )

                        results.append(
                            Metric(
                                cells[0],
                                value,
                                match.group(2),
                                year,
                                None,
                                src,
                                (
                                    f"p{page_number} "
                                    f"table{table_number} "
                                    f"row{row_number} "
                                    f"col{col_number}"
                                ),
                                0.85,
                                "pdf_table",
                                raw=" | ".join(cells),
                                boundary=boundary
                            )
                        )

            for line in text.splitlines():

                years = _hdr_years(line)

                if len(years) >= 2:
                    state["years"] = years

                line_boundary = _detect_boundary(line)

                results.extend(
                    _parse_row_line(
                        line,
                        src,
                        f"p{page_number}",
                        method,
                        confidence,
                        state["years"],
                        line_boundary
                    )
                )

            if all(
                item in text
                for item in ("Scope 1", "Scope 2", "Scope 3")
            ):
                totals = re.findall(
                    r"Total emissions:\s*([\d,]+)\s*tCO.e",
                    text,
                    re.I
                )

                for label, raw_value in zip(
                    (
                        "Scope 1 emissions",
                        "Scope 2 emissions",
                        "Scope 3 emissions"
                    ),
                    totals[:3]
                ):
                    results.append(
                        Metric(
                            label,
                            float(raw_value.replace(",", "")),
                            "tCO2e",
                            "FY2025" if "FY 2025" in text else page_year,
                            None,
                            src,
                            f"p{page_number}",
                            0.95,
                            "pdf_text_pattern",
                            raw=f"Total emissions: {raw_value} tCO2e",
                            boundary=_detect_boundary(text)
                        )
                    )

                intensity = re.search(
                    r"([\d.]+)\s*tCO.e/MUSD",
                    text,
                    re.I
                )

                if intensity:
                    results.append(
                        Metric(
                            "Emissions intensity",
                            float(intensity.group(1)),
                            "tCO2e/MUSD",
                            "FY2025" if "FY 2025" in text else page_year,
                            None,
                            src,
                            f"p{page_number}",
                            0.95,
                            "pdf_text_pattern",
                            raw=intensity.group(0),
                            boundary=_detect_boundary(text)
                        )
                    )

    seen = set()
    output = []

    for metric in results:

        key = (
            metric.location.split()[0],
            re.sub(r"\W+", " ", metric.label.lower()).strip(),
            metric.value,
            metric.year,
            metric.boundary
        )

        if key in seen:
            continue

        seen.add(key)
        output.append(metric)

    return output


def extract_excel(path):
    import openpyxl

    src = os.path.basename(path)
    results = []

    workbook_values = openpyxl.load_workbook(
        path,
        data_only=True
    )

    workbook_formulas = openpyxl.load_workbook(
        path,
        data_only=False
    )

    for worksheet in workbook_values.worksheets:

        hidden = worksheet.sheet_state != "visible"
        formula_sheet = workbook_formulas[worksheet.title]

        merged = {}

        for cell_range in worksheet.merged_cells.ranges:

            value = worksheet.cell(
                cell_range.min_row,
                cell_range.min_col
            ).value

            for row in range(
                cell_range.min_row,
                cell_range.max_row + 1
            ):
                for col in range(
                    cell_range.min_col,
                    cell_range.max_col + 1
                ):
                    merged[(row, col)] = value

        rows = list(worksheet.iter_rows())

        if not rows:
            continue

        def cell_value(cell):
            return merged.get(
                (cell.row, cell.column),
                cell.value
            )

        header_index = 0

        for index, row in enumerate(rows[:10]):

            count = sum(
                1
                for cell in row
                if isinstance(cell_value(cell), str)
                and _year(cell_value(cell))
            )

            if count >= 2:
                header_index = index
                break

        header = [
            str(cell_value(cell) or "")
            for cell in rows[header_index]
        ]

        unit_col = next(
            (
                index
                for index, value in enumerate(header)
                if "unit" in value.lower()
            ),
            None
        )

        # Search nearby header rows for reporting boundaries.
        boundary_headers = []

        for header_row in rows[:header_index + 1]:
            boundary_headers.append([
                str(cell_value(cell) or "")
                for cell in header_row
            ])

        column_boundaries = _table_column_boundaries(
            boundary_headers
        )

        for row in rows[header_index + 1:]:

            label = cell_value(row[0])

            if not label or isinstance(label, (int, float)):
                continue

            label = str(label).strip()

            unit = None

            if unit_col is not None and unit_col < len(row):
                unit_value = cell_value(row[unit_col])

                if unit_value not in (None, ""):
                    unit = str(unit_value).strip()

            if unit is None:
                unit_match = re.search(
                    r"\(([^)]{1,25})\)",
                    label
                )

                unit = (
                    unit_match.group(1).strip()
                    if unit_match
                    else None
                )

            for cell in row[1:]:

                if (
                    unit_col is not None
                    and cell.column - 1 == unit_col
                ):
                    continue

                value = cell_value(cell)

                if (
                    isinstance(value, (int, float))
                    and not isinstance(value, bool)
                ):
                    header_value = (
                        header[cell.column - 1]
                        if cell.column - 1 < len(header)
                        else ""
                    )

                    is_formula = str(
                        formula_sheet.cell(
                            cell.row,
                            cell.column
                        ).value
                    ).startswith("=")

                    results.append(
                        Metric(
                            label,
                            float(value),
                            unit,
                            _year(header_value),
                            None,
                            src,
                            f"{worksheet.title}!{cell.coordinate}",
                            0.9 if not is_formula else 0.8,
                            "excel",
                            hidden=hidden,
                            raw=(
                                f"header={header_value}; "
                                f"formula={is_formula}"
                            ),
                            boundary=column_boundaries.get(
                                cell.column - 1
                            )
                        )
                    )

    return results


def extract_word(path):
    import docx

    src = os.path.basename(path)
    document = docx.Document(path)
    results = []

    for index, paragraph in enumerate(document.paragraphs, 1):

        results.extend(
            _from_line(
                paragraph.text,
                src,
                f"para{index}",
                "word",
                0.7
            )
        )

    for table_number, table in enumerate(document.tables, 1):

        header = (
            [cell.text.strip() for cell in table.rows[0].cells]
            if table.rows
            else []
        )

        column_boundaries = _table_column_boundaries(
            [
                [cell.text.strip() for cell in row.cells]
                for row in table.rows[:4]
            ]
        )

        for row_number, row in enumerate(table.rows[1:], 1):

            cells = [
                cell.text.strip()
                for cell in row.cells
            ]

            for col_number, cell in enumerate(cells[1:], 1):

                match = re.fullmatch(
                    rf"({NUM_RE})\s*{UNIT_RE}?",
                    cell
                )

                if not match:
                    continue

                value = _num(match.group(1))

                if value is None:
                    continue

                header_value = (
                    header[col_number]
                    if col_number < len(header)
                    else ""
                )

                results.append(
                    Metric(
                        cells[0],
                        value,
                        match.group(2),
                        _year(header_value),
                        None,
                        src,
                        (
                            f"table{table_number} "
                            f"row{row_number} "
                            f"col{col_number}"
                        ),
                        0.85,
                        "word",
                        raw=" | ".join(cells),
                        boundary=column_boundaries.get(col_number)
                    )
                )

    return results


def extract(path):
    extension = os.path.splitext(path)[1].lower()

    extractors = {
        ".pdf": extract_pdf,
        ".xlsx": extract_excel,
        ".xlsm": extract_excel,
        ".docx": extract_word
    }

    if extension not in extractors:
        raise ValueError(
            f"Unsupported file extension: {extension}"
        )

    return extractors[extension](path)


if __name__ == "__main__":
    import sys
    import json

    metrics = extract(sys.argv[1])

    print(len(metrics), "metrics")

    for metric in metrics[:15]:
        print(
            json.dumps(
                metric.dict(),
                ensure_ascii=False
            )
        )
