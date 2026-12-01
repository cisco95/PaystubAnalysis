import pdfplumber #pip install pdfplumber
import pandas as pd

'''
Important information to scrape from the paystub pdfs:
1. Employer name
2. Check Date
3. Pay Period (period start and end date)
4. Wage Details
        a. Description of Hours Type
        b. Type of Wages (e.g., Regular, Overtime, Holiday, etc.)
        c. Pay Rate
        d. hours worked
5. Refund/Deduction Details
        a. Description of Deduction
        b. Type of Deduction (e.g., Health Insurance, Retirement Plan, Union Dues, etc.)
        c. Amount Deducted
6. Tax Withholding Details
        a. Description of Tax
        b. Type of Tax (e.g., Federal, State, Local, Social Security, Medicare, etc.)
        c. Amount Withheld
7. Additional Details
        a. Type of transaction (e.g., Paid Out or Deducted)
        b. Impact on Gross Pay
        c. Impact on Taxable Wages
'''
                
'''
High level flow of code:
✅1. Read the PDF file using pdfplumber and extract tables from each page.
✅2. Process the extracted tables into a manageable format. 
3. Identify and extract relevant information from the tables based on the important information listed above.
4. Store the extracted information in a structured format (e.g., dictionary or DataFrame) for further analysis or reporting.
5. Return or save the structured data for use in other parts of the application or for export to a file format like CSV or Excel.
'''

# 1. Read the PDF file using pdfplumber and extract tables from each page.


def pdfProcessor(file_path):
        storage = []
        fullTables = []
        with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                        for table in page.extract_tables():
                                clean_table = [row for row in table if any(cell is not None and cell.strip() != "" for cell in row)]
                                clean_table = [[cell if cell is not None else "" for cell in row] for row in table]
                                fullTables.append(table)
                                for row in clean_table:
                                        temp = []
                                        for item in row:
                                                if item:
                                                        temp.append(item)
                                        storage.append(temp)
                                        temp = []
        return fullTables


# 2. Process the extracted tables into a manageable format.
def makeTables(scrapedData):
        listOfTables = []
        scrapedData.pop(0)
        for row in scrapedData:
                tableName = row[0][0]
                tableHeaders = row[2][:-1]
                tableData = [r[:-1] for r in row[3:]]

                # print(f"Table Name: {tableName}")
                # print(f"Table Headers: {tableHeaders}")
                # print(f"Table Data: {tableData}")

                df = pd.DataFrame(tableData, columns=[header for header in tableHeaders])
                listOfTables.append((tableName, df))

        return listOfTables


temp_relevantInfo = ["WAGES", "REFUNDS OR DEDUCTIONS", "TAX WITHHOLDING"]

# 3. Identify and extract relevant information from the tables based on the important information listed above.
def extractRelevantInfo(tables, relevantInfo=temp_relevantInfo):
        pass