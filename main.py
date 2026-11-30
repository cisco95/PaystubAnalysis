from paystubTools import *
import user_interface

def printPDFContentsToText(storage, outputFileName):
        with open(f"{outputFileName}.txt", "w") as file:
                for row in storage:
                        file.write(f"{row}\n")

        print("Done!")

def printPDFContentsToCSV(storage, outputFileName):
        df = pd.DataFrame(storage)
        df.to_csv(f"{outputFileName}.csv", index=False)
        print("Done!")


if __name__ == "__main__":
        user_interface.test()
        # filename = user_interface.promptUser()
        filename = "Fake_Payslip-05_22_2026.pdf"
        PDFTableItemsList = pdfProcessor(filename)
        # printPDFContentsToText(PDFTableItemsList, "testOutputsText")
        # printPDFContentsToCSV(PDFTableItemsList, "testOutputsCSV")

        listOfTables = makeTables(PDFTableItemsList)
        refinedTables = extractRelevantInfo(listOfTables)

        # printPDFContentsToText(listOfTables, "testOutputs")
        for tableName, table in enumerate(refinedTables):
                printPDFContentsToText(table, f"{tableName}")

                # print(f"Table Name: {item[0]}")
                # print(f"Table Data:\n {item[1]}")
        





