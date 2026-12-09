DevOps Demo Project / Демонстрационный проект DevOps
English · Русский
English
Two Apache instances serve one site behind NGINX. Bash scripts monitor HTTP responses and test availability after one instance stops. A separate script restores a SQLite backup and verifies the recovered records.
Component	Scenario	How to verify
Containerized website	Serve a static site with Apache and Docker Compose. Bind the port to localhost and mount the content read-only.	Open http://localhost:8080 after startup.
HTTP monitoring	Distinguish a working endpoint from an HTTP error or unexpected response body.	Check the healthy URL and then a missing path.
Database recovery	Back up an SQLite inventory and restore it to a new database.	Inspect the integrity check and verify both restored records.
Single-instance failure	Stop one of two Apache containers behind NGINX.	Check site content and backend identity, then restore both instances.
Test failover
Run `bash monitor/failover.sh` from the repository root. It starts the stack, waits until both backends answer through port 8080, then stops the container named `site`. For each of ten samples it checks that `/instance.txt` identifies `site-b` and that the homepage contains the expected text. The script restarts `site` and checks that both names reappear. The phase output is the test record. The stack stays up for inspection. Run `docker compose -f web/compose.yaml down` to remove it.
NGINX distributes requests between the backends and can retry a failed connection on the other backend. Both containers share a host and one proxy. This exercise checks sampled availability after a backend stop. Host or proxy failure and requests in flight during the stop are outside its scope.
Run the demo
From the repository root in Linux, macOS or WSL with Docker Compose, Bash, curl and Python 3 available:
~~~sh
docker compose -f web/compose.yaml up -d
bash monitor/check.sh
bash monitor/check.sh http://127.0.0.1:8080/missing
docker compose -f web/compose.yaml down
python3 data/restore_lab.py
~~~
Wait for Apache to start before checking it. The first check should print OK. The missing endpoint should print FAIL and exit with status 1. The recovery script prints PASS and removes its temporary databases automatically.
Design choices
The HTTP probe checks the response body as well as the HTTP status. A server returning a generic page with status 200 for every path would otherwise appear healthy. The restore exercise reads from the recovered copy and compares its rows with the expected inventory. The checks are wired into the GitHub Actions workflow.
Security checks
CI validates the resolved Compose configuration before starting the stack. Only the proxy may publish a port (127.0.0.1:8080), host networking is disallowed and host bind mounts must be read-only. The missing-page check requires HTTP 404. The security job checks tracked environment filenames and uses Trivy to scan the checked-out files for secrets and the images listed by Compose for fixable critical vulnerabilities. See the workflow for results criteria.
Русский
Два экземпляра Apache обслуживают один сайт за NGINX. Bash-скрипты проверяют HTTP-ответы и доступность сайта после остановки одного экземпляра. Отдельный скрипт восстанавливает базу SQLite из резервной копии и сверяет записи.
Компонент	Задача	Как проверить результат
Сайт в контейнере	Запустить статический сайт на Apache через Docker Compose. Порт доступен только на локальном компьютере, файлы сайта подключены в режиме чтения.	После запуска открыть http://localhost:8080.
Мониторинг HTTP	Определить, вернул ли сервис ожидаемый ответ.	Запустить скрипт для рабочего адреса, затем для отсутствующей страницы и сравнить результаты.
Восстановление базы данных	Создать резервную копию реестра сервисов SQLite и восстановить её в отдельную базу.	Скрипт проверяет целостность восстановленной базы и сверяет обе записи с исходными данными.
Отказ одного экземпляра	Остановить один из двух контейнеров Apache за NGINX.	Проверить содержимое сайта и имя ответившего экземпляра, затем вернуть оба в работу.
Как проверить отказоустойчивость
Из корня проекта выполни `bash monitor/failover.sh`. Скрипт запустит стенд, дождётся ответов от обоих экземпляров через порт 8080 и остановит контейнер `site`. В каждой из десяти проверок он запросит `/instance.txt` и главную страницу. Ожидаемый результат — имя `site-b` и исходный текст сайта. Затем скрипт запустит `site` и проверит, что через балансировщик снова отвечают оба экземпляра. Ход проверки виден в терминале. Стенд останется запущенным для осмотра. Команда для удаления контейнеров — `docker compose -f web/compose.yaml down`.
NGINX распределяет запросы между экземплярами и при ошибке соединения может повторить запрос на другом экземпляре. Оба контейнера работают на одном хосте за одним балансировщиком. Тест проверяет доступность в моменты запросов после остановки контейнера. Отказ хоста, отказ балансировщика и запросы в момент остановки требуют отдельных проверок.
Запуск
Выполняй команды из корня репозитория в Linux, macOS или WSL. Для запуска понадобятся Docker Compose, Bash, curl и Python 3.
~~~sh
docker compose -f web/compose.yaml up -d
bash monitor/check.sh
bash monitor/check.sh http://127.0.0.1:8080/missing
docker compose -f web/compose.yaml down
python3 data/restore_lab.py
~~~
Дождись запуска Apache перед первой HTTP-проверкой. Для рабочего адреса скрипт выведет `OK`. Для отсутствующей страницы `/missing` ожидаемый результат — `FAIL` и код завершения `1`. После проверки восстановления базы скрипт выведет `PASS` и автоматически удалит временные базы.
Как устроены проверки
Скрипт мониторинга проверяет HTTP-статус и содержимое ответа. Так он обнаружит сбой, даже если сервер вернёт страницу-заглушку со статусом `200`. Скрипт восстановления читает записи из восстановленной копии и сравнивает их с ожидаемым списком сервисов. Проверки включены в процесс GitHub Actions.
Проверки безопасности
Перед запуском CI проверяет итоговую конфигурацию Compose. Только прокси может публиковать порт (127.0.0.1:8080), использование сети хоста запрещено, а каталоги и файлы хоста подключаются только для чтения. Для отсутствующей страницы ожидается HTTP 404. Отдельное задание проверяет имена отслеживаемых файлов окружения. Trivy ищет секреты в текущих файлах и критические уязвимости с доступным исправлением в образах, перечисленных в Compose. Условия прохождения заданы в workflow.
Выполняй команды из корня репозитория в Linux, macOS или WSL. Для запуска понадобятся Docker Compose, Bash, curl и Python 3.
docker compose -f web/compose.yaml up -d
bash monitor/check.sh
bash monitor/check.sh http://127.0.0.1:8080/missing
docker compose -f web/compose.yaml down
python3 data/restore_lab.py
Дождись запуска Apache перед первой HTTP-проверкой. Для рабочего адреса скрипт выведет OK. Для отсутствующей страницы /missing ожидаемый результат — FAIL и код завершения 1. После проверки восстановления базы скрипт выведет PASS и автоматически удалит временные базы.
Как устроены проверки
Скрипт мониторинга проверяет HTTP-статус и содержимое ответа. Так он обнаружит сбой, даже если сервер вернёт страницу-заглушку со статусом 200. Скрипт восстановления читает записи из восстановленной копии и сравнивает их с ожидаемым списком сервисов. Проверки включены в [процесс GitHub Actions](.github/workflows/check.yml).
Проверки безопасности
Перед запуском CI проверяет итоговую конфигурацию Compose. Только прокси может публиковать порт (127.0.0.1:8080), использование сети хоста запрещено, а каталоги и файлы хоста подключаются только для чтения. Для отсутствующей страницы ожидается HTTP 404. Отдельное задание проверяет имена отслеживаемых файлов окружения. Trivy ищет секреты в текущих файлах и критические уязвимости с доступным исправлением в образах, перечисленных в Compose. Условия прохождения заданы в [workflow](.github/workflows/check.yml).
