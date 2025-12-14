import os
import csv
import argparse

# --------------------
# Args
parser = argparse.ArgumentParser(
    prog='Photo Dumps Scanner',
    description='This program takes a CSV file produced by search_and_report. '
                'It uses this to makes copies of the non-dupe files, and sorts them '
                'into folders named with the year & month of last modification.')

parser.add_argument('-i', '--input',
                    default="")
parser.add_argument('-o', '--output',
                    default="./output/")
parser.add_argument('-v', '--verbose',
                    default=False,
                    action='store_true')
args = parser.parse_args()

rows = []
error_file = "errors.log"


# --------------------
# Main
def main():
    global rows

    # Load the data
    with open(args.input, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)

    # loop and copy
    for r in rows:
        if r['duplicate'] == '':
            process_and_copy(r)


def process_and_copy(r):
    dupe_counter = 0
    if args.verbose:
        print(f"PROCESSING ROW:\n{r}")

    destination_dir_name = f"{r['c_year']}/{r['c_month']}"
    destination_dir_path = os.path.join(args.output, destination_dir_name)
    if args.verbose:
        print(f"CHECKING FOR DEST. DIR: {destination_dir_name}")

    if not os.path.exists(destination_dir_path):
        print(f"CREATING NEW DESTINATION DIR: {destination_dir_name}")
        os.makedirs(destination_dir_path)

    destination_file_path = os.path.join(destination_dir_path, r['name'])
    while os.path.exists(destination_file_path):
        new_filename = f"D_{dupe_counter}_{r['name']}"
        destination_file_path = os.path.join(destination_dir_path, new_filename)
        dupe_counter += 1

    source_file_path = os.path.join(r['root'], r['name'])

    # Escape for os terminal cp
    source_file_path = escape_path(source_file_path)
    destination_file_path = escape_path(destination_file_path)
    print(f"COPYING:\n{source_file_path}\n{destination_file_path}")

    try:
        os.system(f"cp {source_file_path} {destination_file_path}")
    except Exception as e:
        with open(error_file, 'a') as f:
            f.write(f"{e}")


def escape_path(p):
    return (p.replace(' ', '\ ').
            replace('(', '\(').
            replace(')', '\)'))


if __name__ == "__main__":
    main()
