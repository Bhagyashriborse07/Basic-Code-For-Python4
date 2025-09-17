
from __future__ import annotations
import os
import sys
from datetime import datetime
from typing import Optional

import pandas as pd

CSV_FILE = "expenses.csv"
DATE_FMT = "%Y-%m-%d"

COLUMNS = [
    "id",
    "date",
    "category",
    "description",
    "amount",
    "payment_method",
]


def _ensure_csv(csv_path: str = CSV_FILE) -> None:
    
    if not os.path.exists(csv_path):
        df = pd.DataFrame(columns=COLUMNS)
        df.to_csv(csv_path, index=False)


def _read_df(csv_path: str = CSV_FILE) -> pd.DataFrame:
    _ensure_csv(csv_path)
    df = pd.read_csv(csv_path)
    
    if df.empty:
        df = pd.DataFrame(columns=COLUMNS)
    else:
       
        if "id" in df.columns:
            df["id"] = pd.to_numeric(df["id"], errors="coerce").astype("Int64")
        if "amount" in df.columns:
            df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
        if "date" in df.columns:
            df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.date
        
        for col in ["category", "description", "payment_method"]:
            if col in df.columns:
                df[col] = df[col].fillna("")
    return df


def _write_df(df: pd.DataFrame, csv_path: str = CSV_FILE) -> None:
    
    if "date" in df.columns:
        df = df.copy()
        df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.strftime(DATE_FMT)
    df.to_csv(csv_path, index=False)



def next_id(df: pd.DataFrame) -> int:
    if df.empty or "id" not in df.columns or df["id"].isna().all():
        return 1
    return int(df["id"].max()) + 1


def validate_date(date_str: str) -> datetime.date:
    try:
        return datetime.strptime(date_str, DATE_FMT).date()
    except ValueError:
        raise ValueError(f"Invalid date format. Use {DATE_FMT} (e.g., 2025-09-01).")


def add_expense(
    date: str,
    category: str,
    description: str,
    amount: float,
    payment_method: str = "",
    csv_path: str = CSV_FILE,
) -> int:
    df = _read_df(csv_path)
    _date = validate_date(date)
    try:
        amt = float(amount)
    except Exception:
        raise ValueError("Amount must be a number.")
    if amt <= 0:
        raise ValueError("Amount must be greater than 0.")

    row = {
        "id": next_id(df),
        "date": _date,
        "category": category.strip(),
        "description": description.strip(),
        "amount": amt,
        "payment_method": payment_method.strip(),
    }
    df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    _write_df(df, csv_path)
    return int(row["id"])  # return the new id


def delete_expense(expense_id: int, csv_path: str = CSV_FILE) -> bool:
    df = _read_df(csv_path)
    if df.empty:
        return False
    before = len(df)
    df = df[df["id"] != int(expense_id)]
    after = len(df)
    if after == before:
        return False
    _write_df(df, csv_path)
    return True


def list_expenses(
    csv_path: str = CSV_FILE,
    category: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
) -> pd.DataFrame:
    df = _read_df(csv_path)
    if df.empty:
        return df

   
    if category:
        df = df[df["category"].str.lower() == category.lower()]
    if date_from:
        df = df[df["date"] >= validate_date(date_from)]
    if date_to:
        df = df[df["date"] <= validate_date(date_to)]

    
    df = df.sort_values(["date", "id"], ascending=[False, False]).reset_index(drop=True)
    return df




def total_spend(csv_path: str = CSV_FILE) -> float:
    df = _read_df(csv_path)
    return float(df["amount"].sum()) if not df.empty else 0.0


def totals_by_category(csv_path: str = CSV_FILE) -> pd.DataFrame:
    df = _read_df(csv_path)
    if df.empty:
        return pd.DataFrame(columns=["category", "total"])
    out = (
        df.groupby("category", dropna=False)["amount"].sum().reset_index().rename(columns={"amount": "total"})
    )
    out = out.sort_values("total", ascending=False).reset_index(drop=True)
    return out


def totals_by_month(csv_path: str = CSV_FILE) -> pd.DataFrame:
    df = _read_df(csv_path)
    if df.empty:
        return pd.DataFrame(columns=["year_month", "total"])
    tmp = df.copy()
    tmp["year_month"] = pd.to_datetime(tmp["date"]).dt.to_period("M").astype(str)
    out = (
        tmp.groupby("year_month")["amount"].sum().reset_index().rename(columns={"amount": "total"})
    )
    out = out.sort_values("year_month").reset_index(drop=True)
    return out


def export_summary_excel(path: str = "expense_summary.xlsx", csv_path: str = CSV_FILE) -> str:
    
    with pd.ExcelWriter(path) as writer:
        _read_df(csv_path).to_excel(writer, sheet_name="All", index=False)
        totals_by_category(csv_path).to_excel(writer, sheet_name="ByCategory", index=False)
        totals_by_month(csv_path).to_excel(writer, sheet_name="ByMonth", index=False)
    return os.path.abspath(path)




def plot_spend_by_category(csv_path: str = CSV_FILE, out_path: str = "spend_by_category.png") -> Optional[str]:
    try:
        import matplotlib.pyplot as plt  # optional dependency
    except Exception:
        print("matplotlib not installed; skipping plot.")
        return None

    df = totals_by_category(csv_path)
    if df.empty:
        print("No data to plot.")
        return None

    plt.figure()
    plt.bar(df["category"].astype(str), df["total"])
    plt.title("Spend by Category")
    plt.xlabel("Category")
    plt.ylabel("Total")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(out_path, dpi=160)
    plt.close()
    return os.path.abspath(out_path)




def prompt(msg: str) -> str:
    return input(msg).strip()


def cli_loop():
    _ensure_csv(CSV_FILE)
    MENU = (
        "\nExpense Tracker — Choose an option:\n"
        "1) Add expense\n"
        "2) Delete expense\n"
        "3) List expenses\n"
        "4) Show total spend\n"
        "5) Show totals by category\n"
        "6) Show totals by month\n"
        "7) Export Excel summary\n"
        "8) Plot spend-by-category (PNG)\n"
        "9) Quit\n"
    )

    while True:
        print(MENU)
        choice = prompt("Enter 1-9: ")

        try:
            if choice == "1":
                date = prompt(f"Date ({DATE_FMT}): ")
                category = prompt("Category: ")
                description = prompt("Description: ")
                amount = prompt("Amount: ")
                payment_method = prompt("Payment method (Cash/UPI/Card/etc): ")
                new_id = add_expense(date, category, description, float(amount), payment_method)
                print(f"✅ Added expense with ID {new_id}.")

            elif choice == "2":
                expense_id = int(prompt("Enter ID to delete: "))
                ok = delete_expense(expense_id)
                print("🗑️ Deleted." if ok else "ID not found.")

            elif choice == "3":
                cat = prompt("Filter by category (leave blank for all): ") or None
                df = list_expenses(category=cat)
                if df.empty:
                    print("No expenses found.")
                else:
                    print(df.to_string(index=False))

            elif choice == "4":
                print(f"Total spend: ₹{total_spend():.2f}")

            elif choice == "5":
                df = totals_by_category()
                print("No data." if df.empty else df.to_string(index=False))

            elif choice == "6":
                df = totals_by_month()
                print("No data." if df.empty else df.to_string(index=False))

            elif choice == "7":
                path = export_summary_excel()
                print(f"📄 Exported: {path}")

            elif choice == "8":
                path = plot_spend_by_category()
                print(f"🖼️ Saved plot: {path}" if path else "Plot not created.")

            elif choice == "9":
                print("Goodbye!")
                break
            else:
                print("Please choose a valid option (1-9).")
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    try:
        cli_loop()
    except KeyboardInterrupt:
        print("\nExiting…")
        sys.exit(0)
