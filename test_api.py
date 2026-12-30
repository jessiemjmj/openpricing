import unittest
from io import BytesIO
from fastapi.testclient import TestClient
from openpyxl import load_workbook
from api import app

client = TestClient(app)
data = "segment,cost,usage,scenario\nA,1,600,500\nB,3,300,300\nC,10,100,200"


class Quotes(unittest.TestCase):
    def test_mix(self):
        row = client.post("/quote", json=dict(data=data)).json()[0]
        self.assertEqual(list(row.values()), ["All",2.5,3.58,30.17,3.4,5.03])

    def test_fixed(self):
        self.assertEqual(client.post("/quote", json=dict(data=data, mode="fixed",value="3.20")).json()[0]["margin"],21.88)

    def test_groups(self):
        rows = client.post("/quote", json=dict(data=data, mode="markup",group="segment")).json()
        self.assertEqual([r["price"] for r in rows],[1.3,3.9,13])

    def test_invalid(self):
        for args in [dict(value="100"),dict(group="missing"),dict(data=data.replace(",1,",",,")),
                     dict(data="cost,usage,scenario\n1,0,2")]:
            self.assertEqual(client.post("/quote",json={"data":data,**args}).status_code,422)

    def test_export(self):
        file = client.post("/export",json=dict(data=data.replace("A,","=1+1,"),group="segment"))
        self.assertEqual(load_workbook(BytesIO(file.content)).active["A2"].data_type,"s")
