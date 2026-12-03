import csv
from datetime import datetime
from pathlib import Path
from typing import Any


def csv_to_dict_swedbank(input_csv: str | Path) -> dict[str, list[Any]] | None:
	validation_headers = (
		[
			"Kliendi konto", "Reatüüp", "Kuupäev", "Saaja/Maksja", "Selgitus", "Summa",
			"Valuuta", "Deebet/Kreedit", "Arhiveerimistunnus", "Tehingu tüüp",
			"Viitenumber", "Dokumendi number",
		],
		[
			"Client account", "Row type", "Date", "Beneficiary/Payer", "Details", "Amount",
			"Currency", "Debit/Credit", "Transfer reference", "Transaction type",
			"Reference number", "Document number",
		],
		[
			"Счëт клиентa", "Строковый тип", "Дата", "Получатель/Плательщик", "Пояснение",
			"Сумма", "Currency", "Дебит/Кредит", "Архивный признак", "Тип сделки",
			"Номер ссылки", "Номер документа",
		],
	)
	data: dict[str, list[Any]] = {
		"IBAN": [], "date": [], "description": [], "amount": [], "currency": []
	}

	with open(input_csv, encoding="utf-8-sig", newline="") as csvfile:
		reader = csv.reader(csvfile, delimiter=";")
		header = next(reader, None)
		while header and header[-1] == "":
			header.pop()
		if header not in validation_headers:
			return None

		for row_number, row in enumerate(reader, start=2):
			if not row:
				continue
			if len(row) <= 1:
				raise ValueError(f"Swedbank row {row_number} has too few columns")
			if row[1] != "20":
				continue
			if len(row) <= 7:
				raise ValueError(f"Swedbank row {row_number} has too few columns")
			try:
				date = datetime.strptime(row[2], "%d.%m.%Y").strftime("%Y%m%d")
				amount = float(row[5].replace(",", "."))
			except ValueError as error:
				raise ValueError(f"Swedbank row {row_number} has an invalid date or amount") from error

			if row[7] == "K":
				amount = -abs(amount)

			data["IBAN"].append(row[0])
			data["date"].append(date)
			data["description"].append(row[4])
			data["currency"].append(row[6])
			data["amount"].append(amount)
	return data
