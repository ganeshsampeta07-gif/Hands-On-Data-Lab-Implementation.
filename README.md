# Hands-On Data Lab Implementation – Data Analysis Using Python

## Project overview

This beginner-friendly internship project explores a realistic, reproducible student performance dataset with Python, Pandas, NumPy, and Matplotlib. The same analysis is available as an executed Jupyter notebook and as a command-line Python script.

## Objectives

- Load, inspect, select, filter, sort, group, and enrich tabular data.
- Identify and address missing values, duplicate rows, and data types.
- Calculate descriptive statistics and explain the results.
- Visualize student performance in five clear chart types.
- Summarize findings in plain English.

## Technologies used

- Python 3.10 or later
- Pandas and NumPy
- Matplotlib
- Jupyter Notebook
- VS Code (recommended editor)
- python-docx (used to create the internship report)

## Dataset description

`dataset.csv` contains 123 raw rows (120 unique student records plus three intentionally repeated rows) and seven columns: `student_name`, `gender`, `department`, `attendance_percent`, `marks`, `study_hours_per_week`, and `grade`. A small number of numeric values are intentionally blank to demonstrate cleaning. The sample is generated deterministically with a fixed random seed and has no external data dependencies.

Grades use these score bands: A (85–100), B (75–<85), C (65–<75), D (50–<65), and F (<50). Numeric missing values are filled with their column median after duplicates are removed; grades are then recomputed from the cleaned marks.

## Installation

1. Install Python 3.10 or later and optionally VS Code with the Jupyter extension.
2. Open a terminal in this project folder.
3. (Recommended) Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

4. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

## How to run

Run the complete analysis and regenerate the PNG charts:

```powershell
python data_analysis.py
```

Run without printing the detailed tables:

```powershell
python data_analysis.py --quiet
```

Regenerate the formatted Word report after creating/updating the charts:

```powershell
python build_report.py
```

Open `Hands_On_Data_Lab.ipynb` in VS Code or Jupyter to inspect and rerun the documented analysis. Notebook execution assumes the current working directory is this project folder.

## Analysis performed

- Inspected the first and last five rows, shape, columns, and data types.
- Selected columns; filtered high-scoring students; sorted records; grouped by department; added a study-hours band.
- Counted missing values and duplicates, removed repeated rows, imputed numeric blanks with medians, validated numeric ranges, and recalculated grades.
- Calculated mean, median, mode, minimum, maximum, sample standard deviation, and sample variance for attendance, marks, and weekly study hours.

## Visualizations created

All five chart images are saved in `charts/`:

- `bar_chart.png` — average marks by department.
- `histogram.png` — distribution of student marks.
- `pie_chart.png` — student share by department.
- `line_chart.png` — average marks across weekly study-hour bands.
- `scatter_plot.png` — study hours versus marks, colored by department.

## Key findings

For the included, cleaned sample, Engineering has the highest department average (86.5/100) and Business the lowest (81.1/100). Study hours and marks have a Pearson correlation of +0.74; attendance and marks have a correlation of +0.26. The overall average is 83.0/100, and 45% of records receive an A. These are descriptive patterns in a sample dataset, not evidence that study time or attendance causes a particular result.

## Conclusion

The project demonstrates a complete, repeatable data-analysis workflow, from raw CSV inspection and cleaning to summary statistics, visualizations, and plain-English observations. The analysis is intentionally accessible to beginners and runs locally without paid APIs or credentials.
