
import pandas as pd

from docling.document_converter import DocumentConverter
from docling_core.types.doc import TableItem, TextItem


# ---------------------------------------
# 1. Convert PDF
# ---------------------------------------

converter = DocumentConverter()
result = converter.convert("Fake_Payslip-05_22_2026.pdf")

doc = result.document

# Preserve the complete document reading order
doc_items = list(doc.iterate_items())


# ---------------------------------------
# 2. Collect text following a table
# ---------------------------------------

def get_following_text(doc_items, table_position):
    """
    Collect consecutive text items following a table.

    Stops when another table or section heading is encountered.
    """

    text_values = []

    for item, level in doc_items[table_position + 1:]:

        # Stop when we reach another table
        if isinstance(item, TableItem):
            break

        # Only interested in text items
        if not isinstance(item, TextItem):
            break

        # Get the item's label
        label = getattr(item.label, "value", str(item.label))
        label = str(label).lower()

        # Stop at a new section
        if label in {"section_header", "title"}:
            break

        # Ignore page headers and footers
        if label in {"page_header", "page_footer"}:
            continue

        # Collect ordinary text
        if label == "text" and item.text.strip():
            text_values.append(item.text.strip())

    return text_values


# ---------------------------------------
# 3. Convert collected text into rows
# ---------------------------------------

def append_text_rows(df, text_values):
    """
    Groups consecutive text values into rows matching
    the number of columns in the original DataFrame.
    """

    column_count = len(df.columns)

    if column_count == 0:
        raise ValueError("Cannot append rows to a table without columns.")

    # Split values into complete rows
    rows = [
        text_values[i:i + column_count]
        for i in range(0, len(text_values), column_count)
    ]

    # Don't silently discard incomplete rows
    if rows and len(rows[-1]) != column_count:
        print(
            "WARNING: Incomplete continuation row detected:",
            rows[-1]
        )
        rows.pop()

    if not rows:
        return df, text_values

    # Create a DataFrame using the original column names
    new_df = pd.DataFrame(
        rows,
        columns=df.columns
    )

    # Append to original table
    combined_df = pd.concat(
        [df, new_df],
        ignore_index=True
    )

    return combined_df, (
        text_values[len(rows) * column_count:]
    )

def split_table_by_prefix(df):
    """
    Splits a DataFrame into separate DataFrames based on
    the prefixes before the first period in each column name.

    Example:
        TAX WITHHOLDING.DESCRIPTION
        TAX WITHHOLDING.THIS PERIOD
        TAXABLE WAGES.DESCRIPTION
        TAXABLE WAGES.THIS PERIOD

    Returns:
        {
            "TAX WITHHOLDING": DataFrame,
            "TAXABLE WAGES": DataFrame
        }
    """

    groups = {}

    # Group column positions by their prefixes
    for position, column in enumerate(df.columns):

        column = str(column)

        if "." not in column:
            raise ValueError(
                f"Column '{column}' does not contain a table prefix."
            )

        prefix, column_name = column.split(".", 1)

        prefix = prefix.strip()
        column_name = column_name.strip()

        if not prefix or not column_name:
            raise ValueError(
                f"Invalid column name: '{column}'"
            )

        if prefix not in groups:
            groups[prefix] = []

        groups[prefix].append((position, column_name))

    # Create a separate DataFrame for each prefix
    separated_tables = {}

    for prefix, columns in groups.items():

        positions = [position for position, name in columns]
        column_names = [name for position, name in columns]

        new_df = df.iloc[:, positions].copy()
        new_df.columns = column_names

        separated_tables[prefix] = new_df

    return separated_tables
# ---------------------------------------
# 4. Extract and reconstruct all tables
# ---------------------------------------

tables = []

table_id = 0

for position, (item, level) in enumerate(doc_items):

    if not isinstance(item, TableItem):
        continue

    # Original DataFrame
    df = item.export_to_dataframe(doc=doc)

    # Get page numbers
    pages = sorted(set(
        p.page_no for p in item.prov
    )) if item.prov else []

    # Collect following text
    text_values = get_following_text(
        doc_items,
        position
    )

    # Append reconstructed rows
    df, remaining_text = append_text_rows(
        df,
        text_values
    )

    # Store extracted table
    tables.append({
        "table_id": table_id,
        "pages": pages,
        "dataframe": df,
        "remaining_text": remaining_text
    })

    print(
        f"\nTable {table_id} | Pages: {pages} | "
        f"Added {len(text_values) - len(remaining_text)} "
        "text elements"
    )

    print(df)

    if remaining_text:
        print("Unmatched text:", remaining_text)

    table_id += 1


tax_tables = split_table_by_prefix(
    tables[4]["dataframe"]
)

tax_withholding = tax_tables["TAX WITHHOLDING"]
taxable_wages = tax_tables["TAXABLE WAGES"]

print("\nTAX WITHHOLDING:")
print(tax_withholding)

print("\nTAXABLE WAGES:")
print(taxable_wages)