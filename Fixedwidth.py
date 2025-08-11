import os


def read_file(file_path, field_widths):
    try:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        with open(file_path, 'r', encoding='utf-8') as file:
            lines = file.read().splitlines()
            records = []
            for line in lines:
                if line.strip():
                    if len(line) < sum(field_widths):
                        raise ValueError(f"Line length is shorter than expected: {line}")
                    record = []
                    start_index = 0
                    for width in field_widths:
                        field = line[start_index:start_index + width].strip()
                        record.append(field)
                        start_index += width
                    records.append("".join(record))
            return records
    except FileNotFoundError as e:
        print(f"Error: {e}")
        raise
    except ValueError as e:
        print(f"Error: {e}")
        raise
    except Exception as e:
        print(f"Error reading file {file_path}: {e}")
        raise


def compare_files(file_a_records, file_b_records):
    missing_in_b = []
    missing_in_a = []

    try:
        for record in file_a_records:
            if record not in file_b_records:
                missing_in_b.append(record)

        for record in file_b_records:
            if record not in file_a_records:
                missing_in_a.append(record)

        return missing_in_a, missing_in_b

    except Exception as e:
        print(f"Error during comparison: {e}")
        raise


def generate_report(missing_in_a, missing_in_b):
    try:
        report = []

        if missing_in_a:
            report.append("Records missing in File A:")
            for record in missing_in_a:
                report.append(f"  - {record}")

        if missing_in_b:
            report.append("Records missing in File B:")
            for record in missing_in_b:
                report.append(f"  - {record}")

        return "\n".join(report)

    except Exception as e:
        print(f"Error generating report: {e}")
        raise


def main(file_a_path, file_b_path, field_widths):
    try:
        print("Reading File A...")
        file_a_records = read_file(file_a_path, field_widths)
        print("Reading File B...")
        file_b_records = read_file(file_b_path, field_widths)

        print("Comparing records...")
        missing_in_a, missing_in_b = compare_files(file_a_records, file_b_records)

        print("Generating report...")
        report = generate_report(missing_in_a, missing_in_b)
        print(report)

    except Exception as e:
        print(f"Error during processing: {e}")


file_a_path = 'C:/Users/aman.sharma2/Downloads/Plymouth/Fixed_Width/Files/FixedWidth_Source.txt'
file_b_path = 'C:/Users/aman.sharma2/Downloads/Plymouth/Fixed_Width/Files/FixedWidth_Target.txt'
field_widths = [10, 10, 10, 10, 20, 7, 7]  # Corrected last field to 5 characters

main(file_a_path, file_b_path, field_widths)
