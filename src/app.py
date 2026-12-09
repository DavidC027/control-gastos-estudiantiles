"""Control de Gastos Estudiantiles: registra y resume gastos semanales."""

from datetime import date, datetime, timedelta
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = PROJECT_ROOT / "data" / "gastos.json"
CATEGORIES = ("Transporte", "Almuerzo", "Copias", "Otros")


def load_expenses():
    """Carga los gastos guardados; crea un archivo vacío si aún no existe."""
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        return []
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            expenses = json.load(file)
        return expenses if isinstance(expenses, list) else []
    except (json.JSONDecodeError, OSError):
        print("Aviso: no se pudo leer el archivo de gastos. Se iniciará una lista vacía.")
        return []


def save_expenses(expenses):
    """Guarda la lista de gastos en formato JSON."""
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(expenses, file, ensure_ascii=False, indent=2)


def ask_amount(prompt="Valor del gasto (COP): "):
    """Pide un valor positivo y acepta coma o punto decimal."""
    while True:
        raw = input(prompt).strip().replace(",", ".")
        try:
            amount = float(raw)
            if amount > 0:
                return round(amount, 2)
        except ValueError:
            pass
        print("Ingresa un número mayor que cero, por ejemplo 8500 o 8500.50.")


def ask_date():
    """Pide una fecha válida en formato AAAA-MM-DD."""
    while True:
        raw = input(f"Fecha (AAAA-MM-DD, Enter para hoy {date.today()}): ").strip()
        if not raw:
            return date.today().isoformat()
        try:
            return date.fromisoformat(raw).isoformat()
        except ValueError:
            print("Fecha inválida. Usa el formato AAAA-MM-DD, por ejemplo 2026-12-09.")


def add_expense(expenses):
    """Registra un gasto con categoría, valor, descripción y fecha."""
    print("\nCategorías disponibles:")
    for number, category in enumerate(CATEGORIES, start=1):
        print(f"{number}. {category}")
    while True:
        choice = input("Elige una categoría: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(CATEGORIES):
            category = CATEGORIES[int(choice) - 1]
            break
        print("Elige uno de los números de la lista.")

    amount = ask_amount()
    description = input("Descripción breve: ").strip() or category
    expense_date = ask_date()
    expenses.append({
        "date": expense_date,
        "category": category,
        "description": description,
        "amount": amount,
    })
    save_expenses(expenses)
    print("Gasto guardado correctamente.")


def week_start(day):
    """Devuelve el lunes de la semana de una fecha."""
    return day - timedelta(days=day.weekday())


def weekly_expenses(expenses, today=None):
    """Selecciona los gastos desde el lunes hasta el domingo de esta semana."""
    today = today or date.today()
    monday = week_start(today)
    sunday = monday + timedelta(days=6)
    selected = []
    for expense in expenses:
        try:
            expense_day = date.fromisoformat(expense["date"])
        except (KeyError, TypeError, ValueError):
            continue
        if monday <= expense_day <= sunday:
            selected.append(expense)
    return monday, sunday, selected


def show_summary(expenses, budget=None):
    """Muestra los gastos de esta semana y compara el total con el presupuesto."""
    monday, sunday, current = weekly_expenses(expenses)
    total = sum(float(item.get("amount", 0)) for item in current)
    print(f"\nResumen semanal ({monday} a {sunday})")
    if not current:
        print("Todavía no hay gastos registrados esta semana.")
    else:
        for item in sorted(current, key=lambda entry: entry["date"]):
            print(
                f"{item['date']} | {item['category']:<10} | "
                f"{item['description']} | ${float(item['amount']):,.2f} COP"
            )
    print(f"Total gastado: ${total:,.2f} COP")
    if budget is not None:
        remaining = budget - total
        if remaining < 0:
            print(f"Alerta: superaste tu presupuesto por ${abs(remaining):,.2f} COP.")
        else:
            print(f"Te quedan ${remaining:,.2f} COP de tu presupuesto semanal.")


def ask_budget(current_budget=None):
    """Pide un presupuesto semanal positivo o permite conservar el anterior."""
    while True:
        prompt = "Presupuesto semanal en COP"
        if current_budget is not None:
            prompt += f" (actual ${current_budget:,.2f}; Enter para conservarlo)"
        raw = input(prompt + ": ").strip().replace(",", ".")
        if not raw and current_budget is not None:
            return current_budget
        try:
            value = float(raw)
            if value > 0:
                return round(value, 2)
        except ValueError:
            pass
        print("Ingresa un número mayor que cero.")


def main():
    """Ejecuta el menú principal de la aplicación."""
    expenses = load_expenses()
    budget = None
    print("=== Control de Gastos Estudiantiles ===")
    while True:
        print("\n1. Registrar un gasto\n2. Ver resumen semanal\n3. Definir presupuesto semanal\n4. Salir")
        option = input("Selecciona una opción: ").strip()
        if option == "1":
            add_expense(expenses)
        elif option == "2":
            show_summary(expenses, budget)
        elif option == "3":
            budget = ask_budget(budget)
            print("Presupuesto semanal actualizado.")
        elif option == "4":
            print("Tus datos quedaron guardados. ¡Hasta luego!")
            break
        else:
            print("Opción no válida. Elige un número del 1 al 4.")


if __name__ == "__main__":
    main()
