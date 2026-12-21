# psyscore_service
Файлы: service.py, parser.py (+ pipeline.py, run_e1.py, gold_registry.py — копии из ноутбука), Dockerfile, docker-compose.psyscore.yml, INTEGRATION.md.
Проверки (без GPU и без Ollama): `python smoke_test.py` (сервис, PS_BACKEND=mock; нужен каталог ps_data через E1_DATA, иначе используется встроенное описание cesd), `python test_truncation.py` (алярм обрезки), `E1_DATA=<путь>/ps_data python test_gold.py` (эталоны).
Запуск: `docker build -t psyscore . && docker run -p 8000:8000 -v ps_out:/data/ps_out -v ps_reg:/data/ps_registry -e PS_API_BASE=http://host.docker.internal:11434/v1 psyscore`
