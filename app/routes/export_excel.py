import pandas as pd
from io import BytesIO
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side

router = APIRouter()

@router.post("/export-excel")
async def export_excel(request: Request):
    """Export a verification report to Excel."""
    try:
        data = await request.json()
        report = data.get("report")

        if not report:
            raise HTTPException(status_code=400, detail="No report data provided")

        df = pd.DataFrame([report])
        df.columns = [str(c).strip().replace("\n", " ").replace("  ", " ") for c in df.columns]

        output = BytesIO()
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="Verification Report")
            sheet = writer.sheets["Verification Report"]

            # Styling
            header_font = Font(bold=True, color="FFFFFF", size=11)
            header_fill = PatternFill(start_color="305496", end_color="305496", fill_type="solid")
            border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )
            align_center_wrap = Alignment(horizontal="center", vertical="center", wrap_text=True)
            align_left_wrap = Alignment(horizontal="left", vertical="top", wrap_text=True)

            for cell in sheet[1]:
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = align_center_wrap
                cell.border = border

            # Adjust column widths
            for column_cells in sheet.columns:
                length = max(len(str(cell.value)) if cell.value else 0 for cell in column_cells)
                sheet.column_dimensions[column_cells[0].column_letter].width = min(length + 3, 60)

            # Color-code eligibility
            eligible_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
            not_eligible_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
            semi_eligible_fill = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")

            eligible_col_index = None
            remarks_col_index = None
            for i, col in enumerate(df.columns, start=1):
                if "Eligible/Not Eligible" in col:
                    eligible_col_index = i
                if "Remarks" in col:
                    remarks_col_index = i

            for row in sheet.iter_rows(min_row=2):
                eligible_status = (
                    row[eligible_col_index - 1].value if eligible_col_index else None
                )
                fill = None
                if eligible_status:
                    status = str(eligible_status).strip().lower()
                    if status == "eligible":
                        fill = eligible_fill
                    elif status == "not eligible":
                        fill = not_eligible_fill
                    elif status == "semi eligible":
                        fill = semi_eligible_fill

                for j, cell in enumerate(row, start=1):
                    cell.alignment = align_left_wrap if remarks_col_index and j == remarks_col_index else align_center_wrap
                    cell.border = border
                    if fill:
                        cell.fill = fill

        output.seek(0)
        filename = f"Candidate_Report_{report.get('Application No.', 'Unknown')}.xlsx"

        return StreamingResponse(
            output,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error exporting Excel: {str(e)}")
