import io
from logging import getLogger

import pandas as pd
from bs4 import BeautifulSoup
from app.utils import extract_semester

logger = getLogger(__name__)

class Parser:
    def parse_result(self, result_page):
        soup = BeautifulSoup(result_page, "html.parser")
        usn, name = self.parse_student_info(result_page)
        result = {"usn": usn, "name": name, "results": []}
        csv_results = self.__convert_to_csv(result_page)
        for csv_result in csv_results:
            result["results"].append(self.__csv_to_json(io.StringIO(csv_result)))
        return result

    
    @staticmethod
    def parse_student_info(result_page):
        soup = BeautifulSoup(result_page, "html.parser")
        cells = [td.get_text(strip=True).replace(":", "") for td in soup.find_all("td")]
        data = dict(zip(cells[::2], cells[1::2]))
        usn, name = None, None
        if data.get("University Seat Number") and data.get("Student Name"):
            usn, name = data.get("University Seat Number"), data.get("Student Name")
        else:
            usn = soup.find("div", class_="divTableCell", string="University Seat Number").next_sibling.text.strip()
            name = soup.find("div", class_="divTableCell", string="Student Name").next_sibling.text.strip()
        print(usn, name)
        return usn, name

    @staticmethod
    def __csv_to_json(csv):
        payload = {}
        data = pd.read_csv(csv, on_bad_lines="skip")
        for row in data.iterrows():
            row = row[1]
            if row["Subject Code"] in ["Announced / Updated on", "Requisite AICTE Activity Points Completed"]:
                continue

            payload[row["Subject Code"]] = {
                "Semester": extract_semester(row["Subject Code"]),
                "Subject Name": row["Subject Name"],
                "Internal Marks": row["Internal Marks"],
                "External Marks": row["External Marks"],
                "Total": row["Total"],
                "Result": row["Result"],
                "Announced on": row["Announced / Updated on"]
            }
        return payload


    @staticmethod
    def __convert_to_csv(result_page):
        res_count = 0
        results = []
        soup = BeautifulSoup(result_page, "html.parser")
        for row in soup.find_all("div", class_="divTableRow"):
            if len(row.get_text()) > 0:
                try:
                    for child in row.children:
                        content = child.text.rstrip().lstrip()
                        if "P -> PASS" in content:
                            break
                        if content == "Subject Code":
                            results.append("")
                            res_count += 1
                        if len(content) > 0:
                            results[res_count - 1] += f'{content.replace("\n", "")},'
                    results[res_count - 1] += "\n"
                except Exception as e:
                    logger.error(f"Error processing row: {e}")
                    logger.debug(f"Row content: {row}")
        return results
