# Photo Sorter

This is a small two-step program designed to
help me get my unruly photo backups in order.

`search_and_report` takes a `-i/--input` argument of an absolute path
containing a directory that has a bunch of files in it. This can have
subdirectories with subdirectories, etc. The program will scan from
the provided input root, and generate a CSV file containing a list
of all files in the root, with some metadata about the files, and an
indication if the file is likely a duplicate.

The second program `copy_and_sort` takes this CSV file as `-i/--input`,
and copies all non-duplicate files into a directory specified with `-o/--output`.
The program will sort the copies files from the CSV list into subdirectories
based on the last modification date of the file, in a `YYYY/MM` pattern.
