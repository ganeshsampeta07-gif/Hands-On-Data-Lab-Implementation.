"""Beginner-friendly student performance analysis with Pandas, NumPy, and Matplotlib."""

from pathlib import Path
import argparse

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parent
DATASET_PATH = PROJECT_DIR / "dataset.csv"
CHARTS_DIR = PROJECT_DIR / "charts"
NUMERIC_COLUMNS = ["attendance_percent", "marks", "study_hours_per_week"]


def grade_from_marks(marks: float) -> str:
    """Return a letter grade using the project's documented score bands."""
    if marks >= 85:
        return "A"
    if marks >= 75:
        return "B"
    if marks >= 65:
        return "C"
    if marks >= 50:
        return "D"
    return "F"


def create_sample_dataset(path: Path = DATASET_PATH) -> None:
    """Create reproducible sample data only when the CSV is not already present."""
    if path.exists():
        return

    rng = np.random.default_rng(42)
    departments = np.array(["Computer Science", "Business", "Engineering", "Arts"])
    genders = np.array(["Female", "Male"])
    records = []

    for index in range(120):
        study_hours = float(np.clip(rng.normal(12, 4), 2, 25))
        attendance = float(np.clip(rng.normal(84, 9), 55, 100))
        department_effect = {
            "Computer Science": 3,
            "Business": 0,
            "Engineering": 2,
            "Arts": -1,
        }
        department = str(departments[index % len(departments)])
        marks = float(
            np.clip(
                40 + study_hours * 2.0 + attendance * 0.22
                + department_effect[department] + rng.normal(0, 7),
                25,
                100,
            )
        )
        records.append(
            {
                "student_name": f"Student {index + 1:03d}",
                "gender": str(genders[index % len(genders)]),
                "department": department,
                "attendance_percent": round(attendance, 1),
                "marks": round(marks, 1),
                "study_hours_per_week": round(study_hours, 1),
                "grade": grade_from_marks(marks),
            }
        )

    raw = pd.DataFrame(records)
    raw.loc[[5, 28, 73], "attendance_percent"] = np.nan
    raw.loc[[14, 51, 96], "study_hours_per_week"] = np.nan
    raw.loc[[39, 88], "marks"] = np.nan
    raw.loc[raw["marks"].isna(), "grade"] = np.nan
    raw = pd.concat([raw, raw.iloc[[10, 25, 50]].copy()], ignore_index=True)
    raw.to_csv(path, index=False)


def load_and_clean_data(path: Path = DATASET_PATH) -> tuple[pd.DataFrame, dict]:
    """Load the CSV, report data-quality counts, and return a cleaned copy."""
    create_sample_dataset(path)
    raw = pd.read_csv(path)
    quality = {
        "raw_shape": raw.shape,
        "missing_before": raw.isna().sum(),
        "duplicate_rows": int(raw.duplicated().sum()),
    }

    clean = raw.drop_duplicates().copy()
    for column in NUMERIC_COLUMNS:
        clean[column] = pd.to_numeric(clean[column], errors="coerce")
        clean[column] = clean[column].fillna(clean[column].median())

    clean["student_name"] = clean["student_name"].astype("string").str.strip()
    clean["gender"] = clean["gender"].astype("category")
    clean["department"] = clean["department"].astype("category")
    clean["grade"] = clean["marks"].map(grade_from_marks).astype("category")
    clean["attendance_percent"] = clean["attendance_percent"].clip(0, 100)
    clean["marks"] = clean["marks"].clip(0, 100)
    quality["clean_shape"] = clean.shape
    quality["missing_after"] = clean.isna().sum()
    quality["duplicates_after"] = int(clean.duplicated().sum())
    return clean, quality


def descriptive_statistics(clean: pd.DataFrame) -> pd.DataFrame:
    """Summarize all numeric analysis columns using NumPy and Pandas."""
    rows = {}
    for column in NUMERIC_COLUMNS:
        values = clean[column]
        rows[column] = {
            "Mean": np.mean(values),
            "Median": np.median(values),
            "Mode": values.mode().iloc[0],
            "Minimum": np.min(values),
            "Maximum": np.max(values),
            "Standard deviation": np.std(values, ddof=1),
            "Variance": np.var(values, ddof=1),
        }
    return pd.DataFrame(rows).T


def create_charts(clean: pd.DataFrame, charts_dir: Path = CHARTS_DIR) -> None:
    """Save five labeled visualizations as PNG files."""
    charts_dir.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 10, "axes.titleweight": "bold"})

    department_marks = clean.groupby("department", observed=False)["marks"].mean()
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(department_marks.index.astype(str), department_marks.values, color="#4472C4")
    ax.set(title="Average Marks by Department", xlabel="Department", ylabel="Average marks (out of 100)")
    ax.set_ylim(0, 100)
    ax.bar_label(bars, fmt="%.1f", padding=3)
    ax.tick_params(axis="x", rotation=15)
    fig.tight_layout()
    fig.savefig(charts_dir / "bar_chart.png", dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(clean["marks"], bins=12, color="#70AD47", edgecolor="white")
    ax.set(title="Distribution of Student Marks", xlabel="Marks (out of 100)", ylabel="Number of students")
    fig.tight_layout()
    fig.savefig(charts_dir / "histogram.png", dpi=160)
    plt.close(fig)

    department_counts = clean["department"].value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.pie(
        department_counts.values,
        labels=department_counts.index.astype(str),
        autopct="%1.1f%%",
        startangle=90,
        colors=["#4472C4", "#ED7D31", "#70AD47", "#A5A5A5"],
    )
    ax.set_title("Student Share by Department")
    ax.legend(department_counts.index.astype(str), title="Department", loc="lower left", bbox_to_anchor=(0, -0.08))
    fig.tight_layout()
    fig.savefig(charts_dir / "pie_chart.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    study_bins = pd.cut(
        clean["study_hours_per_week"],
        bins=[0, 5, 10, 15, 20, 30],
        labels=["0-5", "6-10", "11-15", "16-20", "21-30"],
        include_lowest=True,
    )
    study_trend = clean.groupby(study_bins, observed=False)["marks"].mean()
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(study_trend.index.astype(str), study_trend.values, marker="o", linewidth=2, color="#ED7D31", label="Average marks")
    ax.set(title="Average Marks Across Weekly Study-Hour Bands", xlabel="Study hours per week", ylabel="Average marks (out of 100)")
    ax.set_ylim(0, 100)
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(charts_dir / "line_chart.png", dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5))
    for department, group in clean.groupby("department", observed=True):
        ax.scatter(
            group["study_hours_per_week"],
            group["marks"],
            alpha=0.75,
            label=str(department),
        )
    ax.set(title="Study Time and Student Marks", xlabel="Study hours per week", ylabel="Marks (out of 100)")
    ax.legend(title="Department")
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(charts_dir / "scatter_plot.png", dpi=160)
    plt.close(fig)


def make_findings(clean: pd.DataFrame) -> list[str]:
    """Create plain-English findings from the cleaned dataset."""
    by_department = clean.groupby("department", observed=False)["marks"].mean().sort_values(ascending=False)
    correlation = clean["study_hours_per_week"].corr(clean["marks"])
    attendance_correlation = clean["attendance_percent"].corr(clean["marks"])
    return [
        f"{len(clean)} unique student records remain after cleaning.",
        f"{by_department.index[0]} has the highest average marks ({by_department.iloc[0]:.1f}/100); "
        f"{by_department.index[-1]} has the lowest ({by_department.iloc[-1]:.1f}/100).",
        f"Weekly study hours and marks have a {correlation:+.2f} Pearson correlation.",
        f"Attendance and marks have a {attendance_correlation:+.2f} Pearson correlation.",
        f"The overall average mark is {clean['marks'].mean():.1f}/100; "
        f"{(clean['grade'] == 'A').mean():.0%} of students receive grade A.",
    ]


def run_analysis(show_preview: bool = True) -> tuple[pd.DataFrame, pd.DataFrame, list[str]]:
    """Run the complete command-line analysis and create chart images."""
    clean, quality = load_and_clean_data()
    if show_preview:
        raw = pd.read_csv(DATASET_PATH)
        print("First five rows:\n", raw.head(), "\n")
        print("Last five rows:\n", raw.tail(), "\n")
        print(f"Raw dataset shape: {quality['raw_shape']}")
        print("Columns and data types:\n", raw.dtypes, "\n")
        print("Missing values before cleaning:\n", quality["missing_before"])
        print(f"Duplicate rows removed: {quality['duplicate_rows']}")
        print(f"Cleaned dataset shape: {quality['clean_shape']}")
        print("Missing values after cleaning:\n", quality["missing_after"], "\n")
        print("Selected columns:\n", clean[["student_name", "department", "marks", "grade"]].head(), "\n")
        print("Students with marks >= 80, sorted by marks:\n",
              clean.loc[clean["marks"] >= 80, ["student_name", "department", "marks"]]
              .sort_values("marks", ascending=False).head(10), "\n")
        print("Department summary:\n",
              clean.groupby("department", observed=False).agg(
                  students=("student_name", "count"),
                  average_marks=("marks", "mean"),
                  average_attendance=("attendance_percent", "mean"),
              ).round(2), "\n")
        print("Statistics:\n", descriptive_statistics(clean).round(2), "\n")

    create_charts(clean)
    findings = make_findings(clean)
    if show_preview:
        print("Key findings:")
        for finding in findings:
            print(f"- {finding}")
        print(f"\nCharts saved to: {CHARTS_DIR}")
    return clean, descriptive_statistics(clean), findings


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze the included student performance dataset.")
    parser.add_argument("--quiet", action="store_true", help="Create charts without printing the full analysis.")
    args = parser.parse_args()
    run_analysis(show_preview=not args.quiet)


if __name__ == "__main__":
    main()
