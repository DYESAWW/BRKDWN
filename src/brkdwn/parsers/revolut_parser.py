import csv
from datetime import datetime
from pathlib import Path
from typing import Any


def csv_to_dict_revolut(input_csv: str | Path) -> dict[str, list[Any]] | None:
	validation_headers = (
		[
			"Type", "Product", "Started Date", "Completed Date", "Description", "Amount",
			"Fee", "Currency", "State", "Balance",
		],
		[
			"Тип", "Продукт", "Дата начала", "Дата выполнения", "Описание", "Сумма",
			"Комиссия", "Валюта", "State", "Остаток средств",
		],
	)
	data: dict[str, list[Any]] = {
		"IBAN": [], "date": [], "description": [], "amount": [], "currency": []
	}

	with open(input_csv, encoding="utf-8-sig", newline="") as csvfile:
		reader = csv.reader(csvfile, delimiter=",")
		if next(reader, None) not in validation_headers:
			return None

		for row_number, row in enumerate(reader, start=2):
			if not row:
				continue
			if len(row) <= 7:
				raise ValueError(f"Revolut row {row_number} has too few columns")
			try:
				date = datetime.strptime(row[2][:10], "%Y-%m-%d").strftime("%Y%m%d")
				amount = float(row[5])
			except ValueError as error:
				raise ValueError(f"Revolut row {row_number} has an invalid date or amount") from error

			data["IBAN"].append("Revolut (IBAN unknown)")
			data["date"].append(date)
			data["description"].append(row[4])
			data["currency"].append(row[7])
			data["amount"].append(amount)
	return data
