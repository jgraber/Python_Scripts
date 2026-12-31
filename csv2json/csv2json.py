"""Convert a UTF-8 CSV file with a header row to a JSON array on stdout."""

import argparse
import csv
import json
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="CSV file to convert")
    parser.add_argument("-d", "--delimiter", default=",", help="field separator (default: comma)")
    args = parser.parse_args()
    if len(args.delimiter) != 1:
        parser.error("the delimiter must be a single character")

    try:
        with open(args.input, encoding="utf-8-sig", newline="") as source:
            reader = csv.DictReader(source, delimiter=args.delimiter, strict=True)
            headers = reader.fieldnames or []
            if len(set(headers)) != len(headers):
                parser.error("column names must be unique")

            rows = []
            for row in reader:
                if None in row or None in row.values():
                    parser.error(f"unexpected number of fields on line {reader.line_num}")
                rows.append(row)
    except (OSError, UnicodeError, csv.Error) as error:
        parser.error(str(error))

    json.dump(rows, sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
