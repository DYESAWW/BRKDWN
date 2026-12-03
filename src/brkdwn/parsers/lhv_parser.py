import csv
from datetime import datetime
from pathlib import Path
from typing import Any


def csv_to_dict_lhv(input_csv: str | Path) -> dict[str, list[Any]] | None:
	validation_headers = (
		[
			"Customer account no", "Document no", "Date", "Sender/receiver account",
			"Sender/receiver name", "Debit/Credit (D/C)", "Amount", "Reference number",
			"Archiving code", "Description", "Currency", "Personal code or register code",
			"Sender/receiver bank BIC", "Ultimate debtor name", "Transaction reference",
			"Account servicer reference",
		],
		[
			"Kliendi konto", "Dokumendi number", "Kuupäev", "Saaja/maksja konto",
			"Saaja/maksja nimi", "Deebet/Kreedit (D/C)", "Summa", "Viitenumber",
			"Arhiveerimistunnus", "Selgitus", "Valuuta", "Isikukood või registrikood",
			"Saaja/maksja panga BIC", "Makse algataja nimi", "Kande viide",
			"Konto teenusepakkuja viide",
		],
		[
			"Счёт клиента", "Номер документа", "Дата", "Счёт плательщика/получателя",
			"Имя плательщика/получателя", "Дебет/Кредит (D/C)", "Сумма", "Номер ссылки",
			"Признак архивирования", "Пояснение", "Валюта",
			"Личный код или регистрационный код", "BIC банка получателя/плательщика",
			"Имя инициатора платежа", "Ссылка проводки", "Ссылка поставщика счета",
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
			if len(row) <= 10:
				raise ValueError(f"LHV row {row_number} has too few columns")
			try:
				date = datetime.strptime(row[2], "%Y-%m-%d").strftime("%Y%m%d")
				amount = abs(float(row[6].replace(",", ".")))
			except ValueError as error:
				raise ValueError(f"LHV row {row_number} has an invalid date or amount") from error

			if row[5] == "D":
				amount = -amount
			elif row[5] != "C":
				raise ValueError(f"LHV row {row_number} has an invalid debit/credit value")

			data["IBAN"].append(row[0])
			data["date"].append(date)
			data["description"].append(row[9])
			data["currency"].append(row[10])
			data["amount"].append(amount)
	return data
