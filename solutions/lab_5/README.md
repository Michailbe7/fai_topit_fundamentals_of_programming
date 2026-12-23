# CourseTracker 1.0

Консольное приложение для учёта студентов, лабораторных работ и попыток сдачи. Лабораторная № 5 по основам программирования.

## Запуск (Python 3.11+)

Выполните из каталога lab_05:

```bash
python -m venv .venv
```

Активация Windows PowerShell: `.\.venv\Scripts\Activate.ps1`. Linux/macOS: `source .venv/bin/activate`.

```bash
python -m pip install -r requirements.txt
python -m course_tracker
python -m pytest -q
```

Для самого приложения сторонние библиотеки не нужны; pytest нужен только для тестов.

## Команды

| Команда | Действие |
|---|---|
| help / exit / save | Справка / сохранение и выход / сохранение |
| student add s001 "Анна Смирнова" P3120 | Регистрация |
| student list [name\|group\|id] | Сортированный список (по умолчанию name) |
| student show s001 | Карточка |
| student deactivate s001 / student activate s001 | Деактивация / активация |
| student search смир | Поиск по имени, группе, ID |
| lab add lab_01 "Базовые типы" 100 2026-10-15 python,types ["Описание"] | Новая работа |
| lab list / lab show lab_01 / lab search python | Список / карточка / поиск |
| submit s001 lab_01 87.5 "Первая попытка" | Сдача |
| submission accept s001 lab_01 1 | Принять |
| submission reject s001 lab_01 1 "Причина" | Отклонить |
| history s001 | История всех попыток |
| report student s001 / report group / report lab lab_01 / report missing | Отчёты |
| top 5 | Рейтинг активных, включая равных на границе |
| import students data/students.csv / import submissions data/submissions.csv | Импорт |
| export json exports/report.json / export csv exports/report.csv | Экспорт отчётов |
| snapshot create / snapshot restore / undo | Снимок / восстановление / отмена |
| memory / memory profile | Диагностика |

Аргументы с пробелами заключаются в кавычки. Приглашение повторяется после ошибок.

## Форматы данных

Состояние сохраняется в data/state.json при save и exit. Корневой объект содержит массивы students, labs, submissions; даты ISO 8601, теги — массив строк. Пример:

```json
{
  "students": [{"student_id":"s001","full_name":"Анна Смирнова","group":"P3120","registered_at":"2026-10-01","active":true}],
  "labs": [{"laboratory_id":"lab_01","title":"Python","description":"","max_score":100,"deadline":"2026-10-15","tags":["python"]}],
  "submissions": [{"student_id":"s001","laboratory_id":"lab_01","attempt":1,"score":87.5,"submitted_at":"2026-10-10T12:00:00","comment":"","status":"accepted"}]
}
```

CSV UTF-8 (допускается BOM), разделитель запятая, первая строка — заголовок. Студенты:

```csv
student_id,full_name,group
s001,Анна Смирнова,P3120
```

Попытки (работы и студенты должны уже существовать):

```csv
student_id,laboratory_id,score,comment,status,submitted_at
s001,lab_01,87.5,Первая попытка,accepted,2026-10-10T12:00:00
```

comment, status и submitted_at необязательны, номер присваивается автоматически. Отклонённые строки не прерывают импорт. Экспорт JSON включает отчёты студентов, групп и работ. CSV содержит по строке на студента, поля best и missing кодируются JSON внутри CSV.

## Архитектура

- models.py — dataclass-модели и инварианты.
- services.py — Course, операции, поиск, отчёты, итераторы.
- storage.py — JSON, CSV, State, транзакции.
- diagnostics.py — декоратор журнала и память.
- cli.py — shlex, match/case, обработка ошибок.
- exceptions.py — иерархия ошибок.
- tests/ — модульные тесты.

## Правила и ограничения

Попытки всех статусов хранятся в истории. В статистику баллов и прогресс идут только accepted; лучшая оценка берётся по каждой работе, средняя — по всем принятым попыткам. Рейтинг — сумма лучших баллов по работам; нулевая принятая оценка считается сдачей. Неактивные сохраняются в истории и групповой статистике, но не могут сдавать новые работы и исключены из рейтинга. Дедлайн хранится, но не блокирует позднюю сдачу (в ТЗ не задана такая политика). Снимок и undo действуют только в текущем сеансе; состояние курса переживает перезапуск. Глубокие копии истории требуют дополнительной памяти. Приложение рассчитано на одного пользователя, не на конкурентную запись нескольких процессов. Незнакомые команды и ошибки данных обрабатываются без завершения цикла.

Журнал course_tracker.log хранит время, успешные вызовы и ошибки команд. Файлы создаются относительно текущего каталога.
