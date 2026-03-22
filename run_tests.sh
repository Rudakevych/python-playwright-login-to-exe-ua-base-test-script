#!/usr/bin/env bash
# Скрипт запитує email та пароль у консолі, перевіряє їх і запускає тести з цими значеннями.

set -e
cd "$(dirname "$0")"

echo "=== Облікові дані для тесту входу exe.ua ==="
read -r -p "Введіть email: " EXE_UA_EMAIL
read -r -s -p "Введіть пароль: " EXE_UA_PASSWORD
echo ""

# Перевірка порожніх значень
if [[ -z "${EXE_UA_EMAIL// }" ]]; then
  echo "Помилка: email не може бути порожнім." >&2
  exit 1
fi
if [[ -z "${EXE_UA_PASSWORD// }" ]]; then
  echo "Помилка: пароль не може бути порожнім." >&2
  exit 1
fi

# Перевірка на підозрілий ввід (SQL-injection)
SQL_PATTERN="('|\"|--|;|\bSELECT\b|\bUNION\b|\bDROP\b|\bINSERT\b|\bOR\s*1\s*=\s*1\b)"
if echo "$EXE_UA_EMAIL" | grep -qiE "$SQL_PATTERN" || echo "$EXE_UA_PASSWORD" | grep -qiE "$SQL_PATTERN"; then
  echo "Помилка: виявлено недозволені символи або підозрілий ввід (SQL-injection)." >&2
  exit 1
fi

export EXE_UA_EMAIL
export EXE_UA_PASSWORD

# Активація venv, якщо є
if [[ -d "venv" ]]; then
  source venv/bin/activate
fi

echo ""
echo "Запуск тестів..."
exec pytest test_exe_ua_login.py "$@"
