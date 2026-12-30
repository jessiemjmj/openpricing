import csv
from io import StringIO, BytesIO
from pathlib import Path
from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import FileResponse
from openpyxl import Workbook
from pydantic import BaseModel, Field
from engine import quote

app = FastAPI(title="OpenPricing", version="0.1.0")
root = Path(__file__).parent


class Request(BaseModel):
    data: str = Field(max_length=200000)
    mode: str = "margin"
    value: str = "30"
    group: str = ""


@app.get("/")
def home():
    return FileResponse(root/"index.html")


@app.post("/quote")
def calculate(req: Request):
    try:
        reader = csv.DictReader(StringIO(req.data.lstrip("\ufeff")), strict=True)
        cols = reader.fieldnames or []
        if len(cols)>40 or len(set(cols)) != len(cols) or not {"cost","usage","scenario"} <= set(cols):
            raise ValueError("Use unique headers including cost, usage, scenario")
        rows = []
        for row in reader:
            if None in row or None in row.values() or len(rows)>=5000:
                raise ValueError("Check row widths and 5000 row limit")
            rows.append(row)
        return quote(rows, req.mode, req.value, req.group.strip())
    except (ValueError, csv.Error) as exc:
        raise HTTPException(422, str(exc)) from exc


@app.post("/export")
def export(req: Request):
    rows = calculate(req)
    book = Workbook()
    sheet = book.active
    sheet.title = "Quote"
    sheet.append(list(rows[0]))
    for row in rows:
        sheet.append(list(row.values()))
        sheet.cell(sheet.max_row, 1).data_type = "s"
    sheet.freeze_panes = "B2"
    for col in "ABCDEF":
        sheet.column_dimensions[col].width = 22
    buf = BytesIO()
    book.save(buf)
    return Response(buf.getvalue(), media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={"Content-Disposition": "attachment; filename=quote.xlsx"})
