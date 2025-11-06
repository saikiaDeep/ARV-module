import os
import pandas as pd
from fastapi import HTTPException
from app.config import EXCEL_FOLDER

def get_data_from_excel(role: str):
    """Read candidate data from Excel file based on role."""
    # Convert role to filename format (e.g., "AI Engineer" -> "AI-Engineer.xlsx")
    filename = role.replace(" ", "-") + ".xlsx"
    xls_path = os.path.join(EXCEL_FOLDER, filename)
    
    if not os.path.exists(xls_path):
        raise HTTPException(status_code=404, detail=f"Excel file not found for role: {role}")

    try:
        # Read Excel sheets
        table1 = pd.read_excel(xls_path, sheet_name="AppBasicDet")
        table2 = pd.read_excel(xls_path, sheet_name="Education")
        table3 = pd.read_excel(xls_path, sheet_name="Experience")

        # Clean up column names
        table1.columns = table1.columns.str.strip()
        table2.columns = table2.columns.str.strip()
        table3.columns = table3.columns.str.strip()

        # Normalize and convert date columns
        date_cols = ['DateOfBirth', 'postheldfrom', 'postheldto', 'FormSubmitDate', 'updateddate']
        for col in date_cols:
            if col in table1.columns:
                table1[col] = pd.to_datetime(table1[col], errors='coerce').dt.strftime("%Y-%m-%d")
            if col in table3.columns:
                table3[col] = pd.to_datetime(table3[col], errors='coerce').dt.strftime("%Y-%m-%d")

        table1.fillna("", inplace=True)
        table2.fillna("", inplace=True)
        table3.fillna("", inplace=True)

        # Group education and experience
        edu_grouped = (
            table2.groupby(['A_ReferenceNo', 'JobCode'], group_keys=False)
                  .apply(lambda g: g.to_dict(orient='records'), include_groups=False)
                  .to_dict()
        )

        exp_grouped = (
            table3.groupby(['A_ReferenceNo', 'JobCode'], group_keys=False)
                  .apply(lambda g: g.to_dict(orient='records'), include_groups=False)
                  .to_dict()
        )

        # Build final candidate profiles
        candidates = []
        for _, row in table1.iterrows():
            ref = row['A_ReferenceNo']
            job = row['JobCode']
            candidates.append({
                "A_ReferenceNo": ref,
                "JobCode": job,
                "Name": row.get("Name_Of_The_Candidate"),
                "FatherName": row.get("FatherName"),
                "DateOfBirth": row.get("DateOfBirth") or None,
                "Gender": row.get("Gender"),
                "MobileNo": row.get("MobileNo"),
                "Email": row.get("Email"),
                "CategoryID": row.get("CategoryID"),
                "AgeOnLastDate": row.get("AgeOnLastDate"),
                "ExpSummary": row.get("ExpSummary"),
                "Education": edu_grouped.get((ref, job), []),
                "Experience": exp_grouped.get((ref, job), []),
            })

        return candidates

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading Excel file: {str(e)}")
