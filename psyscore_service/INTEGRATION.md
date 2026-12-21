# PsyScore service — интеграция с MindCheck

Сервис `psyscore` (FastAPI, порт **8000**) превращает текст методики + «конструктор формы» в Python-код подсчёта, проверяет его автопроверками и после утверждения психологом считает баллы на CPU за миллисекунды. Внутри — тот же `pipeline.py`, что работает в Kaggle (не изменён).

```
frontend (:3000) ──> main (Ktor, :portnumber) ──> psyscore (:8000) ──> ollama (:11434/v1)
                         └─ /score ─ студенты (много запросов, Ollama не трогается)
```

Тома: `/data/ps\_out` (результаты генерации, отчёты, сырые ответы LLM), `/data/ps\_registry` (утверждённые методики). Фрагмент compose — `docker-compose.psyscore.yml`; env: `PS\_BACKEND` (`openai`|`mock`), `PS\_API\_BASE`, `PS\_MODEL`, `PS\_THINK`, `PS\_N\_RANDOM`.

## Схема окна ввода (фронт)

1. Психолог загружает `.docx`/`.pdf` → `POST /parse` → в окно редактирования приходит `text`, `char\_count`, `limit`, `warnings`. Старый `.doc` не поддерживается: вернётся подсказка пересохранить в `.docx` или вставить текст вручную.
2. Психолог правит текст (оставляет правила подсчёта и ключ, убирает лишнее; при `too\_long` сокращает до 30 000 символов) и заполняет конструктор формы (число пунктов, допустимые ответы, кодировка, выходные ключи).
3. `POST /generate` → `job\_id`. Фронт опрашивает `GET /jobs/{job\_id}` раз в 3–5 с. Генерация идёт минуты (три версии кода + проверки); одновременно выполняется одна генерация, остальные ждут в очереди.
4. Когда `status = done`, фронт показывает `GET /reports/{test\_id}` (HTML-отчёт: автопроверки, таблица влияния пунктов, контрольные случаи для ручной сверки) во фрейме.
5. Психолог решает: `POST /decide/{test\_id}`. После `accept\_beta` методика доступна студентам через `POST /score/{test\_id}`; `POST /rollback/{test\_id}` снимает её.

## Разграничение ответственности

Пайплайн проверяет, что **код соответствует введённому тексту** (согласие трёх независимых версий, отсутствие сбоев, граничные значения, обнаружение обрезки ответа модели). Он **не проверяет опечатки и ошибки самой методики** (напр., пропущенный пункт в ключе, неверная нормировка): за содержание текста и итоговое решение отвечает психолог. Статус принятой методики — всегда «бета». Вердикты: `GREEN` — версии совпали полностью, `YELLOW` — большинство совпало, `RED` — согласия нет / рабочих версий меньше двух / ответ модели обрезан (принять можно только с `force=true`).

## Эндпоинты

### GET /health

```json
{"status":"ok","backend":"openai","model":"qwen3:14b","registry\_tests":2,"jobs\_active":0}
```

### POST /parse (multipart, поле `file`)

Ответ:

```json
{"text":"| Шкала | Пункты |\\n|---|---|\\n...","char\_count":8421,"limit":30000,"too\_long":false,
 "warnings":\[],"ok":true}
```

Для `.doc`: `{"ok":false,"text":"","warnings":\["Старый формат .doc не поддерживается. ... сохраните как .docx ..."], ...}`. Файл > 15 МБ → 413.

### POST /generate (202)

```json
{"test\_id":"beck\_2026","title":"Опросник депрессии Бека","n\_items":13,
 "domains":\[\[0,1,2,3],\[0,1,2,3],\[0,1,2,3],\[0,1,2,3],\[0,1,2,3],\[0,1,2,3],\[0,1,2,3],\[0,1,2],\[0,1,2,3],\[0,1,2,3],\[0,1,2,3],\[0,1,2,3],\[0,1,2,3]],
 "encoding":"answers\[i-1] — баллы за выбранное утверждение в группе i: А=0, Б=1, В=2, Г=3",
 "outputs":{"total":"сумма баллов","level":"0 — до 10; 1 — 20–24; 2 — от 25"},
 "ambiguous\_outputs":\[],
 "text":"<отредактированный психологом текст методики>"}
```

Вместо `domains` можно один `domain: \[0,1,2,3]` (ровно одно из двух). `test\_id` необязателен (a-z0-9\_-, 3–64) — иначе сгенерируется `t\_xxxxxxxx`. Необязательное `versions` (по умолчанию `"D,B,C"`).
Ответ: `{"job\_id":"3f9a1c7d2b10","test\_id":"beck\_2026","status":"queued"}`. Ошибки валидации — 422 с пояснением.

### GET /jobs/{job\_id}

```json
{"job\_id":"3f9a1c7d2b10","test\_id":"beck\_2026","status":"done",
 "result":{"verdict":"YELLOW","verdict\_before\_repair":"YELLOW","selected":"vD","versions":\["vD","vB","vC","vR"],
  "clusters":\[\["vD","vB","vR"],\["vC"]],"checks":\[\["Код выполняется без ошибок на всех входах",true],\["Нет обрезки ответов по лимиту токенов",true]],
  "errors":{},"truncated":\[],"n\_inputs":1190,"n\_adversarial":210,"seconds":412,"model":"qwen3:14b","report\_url":"/reports/beck\_2026"}}
```

`status`: `queued | running | done | failed` (при `failed` есть поле `error`). `errors` — причины сбоя по версиям (в т.ч. `"обрезано по лимиту токенов"`); `truncated` — версии с обрезанным ответом.

### GET /reports/{test\_id}

`text/html` — самодостаточный отчёт (404, если генерации ещё не было).

### POST /decide/{test\_id}

`{"decision":"accept\_beta"}` | `{"decision":"reject"}` | `{"decision":"regenerate"}` (+ `"force":true` для принятия при `RED`, если есть выбранная версия).
`accept\_beta` → `{"test":"beck\_2026","decision":"accept\_beta","status":"beta","version":"vD","verdict":"YELLOW","model":"qwen3:14b","date":"2026-12-09T14:03:11","text\_sha256":"...","forced":false}`. `regenerate` запускает новую генерацию по сохранённому запросу и возвращает `{"job\_id":...}`. 409 — генерация не завершена / нет рабочей версии / `RED` без `force`.

### POST /rollback/{test\_id}

`{"test\_id":"beck\_2026","status":"rolled\_back"}` (404, если методики нет в реестре).

### POST /score/{test\_id}

Запрос: `{"answers":\[0,1,2,0,1,0,3,1,0,2,1,0,1]}` — ровно `n\_items` значений из допустимых для пункта.

```json
{"test\_id":"beck\_2026","result":{"total":12,"level":-1}}
```

Только CPU, без обращения к Ollama; код кешируется и выполняется в ограниченном окружении (белый список импортов, без `open/eval/exec`). 404 — методика не утверждена; 422 — неверная длина/значения.

## Kotlin (Ktor HttpClient, фрагменты)

```kotlin
val http = HttpClient(CIO) { install(ContentNegotiation) { json(Json { ignoreUnknownKeys = true }) }
    install(HttpTimeout) { requestTimeoutMillis = 30\_000 } }
val ps = System.getenv("PSYSCORE\_URL") ?: "http://psyscore:8000"

@Serializable data class ParseResp(val text: String, @SerialName("char\_count") val charCount: Int, val limit: Int,
    @SerialName("too\_long") val tooLong: Boolean, val warnings: List<String>, val ok: Boolean)
suspend fun parse(name: String, bytes: ByteArray): ParseResp = http.post("$ps/parse") {
    setBody(MultiPartFormDataContent(formData { append("file", bytes, Headers.build {
        append(HttpHeaders.ContentDisposition, "filename=\\"$name\\"") }) })) }.body()

@Serializable data class GenerateReq(@SerialName("test\_id") val testId: String? = null, val title: String,
    @SerialName("n\_items") val nItems: Int, val domain: List<Int>? = null, val domains: List<List<Int>>? = null,
    val encoding: String, val outputs: Map<String, String>,
    @SerialName("ambiguous\_outputs") val ambiguousOutputs: List<String> = emptyList(), val text: String)
@Serializable data class JobRef(@SerialName("job\_id") val jobId: String, @SerialName("test\_id") val testId: String, val status: String)
suspend fun generate(r: GenerateReq): JobRef = http.post("$ps/generate") { contentType(ContentType.Application.Json); setBody(r) }.body()

@Serializable data class ScoreReq(val answers: List<Int>)
@Serializable data class ScoreResp(@SerialName("test\_id") val testId: String, val result: Map<String, JsonPrimitive>)
suspend fun score(testId: String, a: List<Int>): ScoreResp = http.post("$ps/score/$testId") {
    contentType(ContentType.Application.Json); setBody(ScoreReq(a)) }.body()
```

Рекомендации: опрос `/jobs` — раз в 3–5 с с таймаутом \~30 мин; `/score` вызывайте из `main` (не напрямую с фронта), значения результата читайте как `JsonPrimitive` (числа бывают целыми и дробными).

## Ограничения v1

Одна генерация одновременно (очередь в памяти процесса: после перезапуска незавершённая задача помечается `failed`); текст методики ≤ 30 000 символов; методики с открытыми текстовыми вопросами не поддерживаются; авторизации в сервисе нет — держите его во внутренней сети compose.



===Дополнительные детали, которые стоит знать при интеграции:===



Кнопки внутри report.html не ходят в сеть сами.

В текущей документации написано: «показывает report.html во фрейме → психолог решает POST /decide». Студент может подумать, что кнопки внутри report.html сами отправляют запрос. Нужно явно дописать: «Кнопки внутри статического report.html только печатают JSON-подсказку; в React нарисуйте свои 3 кнопки под фреймом, которые вызывают POST /decide/{test\_id} через Kotlin-бэкенд» (плюс докинуть в примеры Kotlin-кода ещё две короткие функции для GET /jobs/{id} и POST /decide/{id}).

Пример, как конструктор фронта превращается в запрос /generate.

Явно показать: в БД сайта каждый вопрос хранит {text, options: \[{label, value}]}; студенту показываем label, в /score шлём массив выбранных value, а для /generate бэкенд сам собирает domain и строку encoding из этих label = value.

Ограничение на имена ключей outputs.

service.py проверяет, что имена шкал — валидные Python-идентификаторы (isidentifier()). Если разработчик с фронта передаст "Общий балл" с пробелом или "1\_шкала" с цифры, сервис вернёт 422. Стоит дописать в 1 строку: «ключи outputs генерируйте автоматически в виде scale\_1, scale\_2 (латиница без пробелов и цифр в начале), а русское название пишите в значении».

OLLAMA\_CONTEXT\_LENGTH=32768 в их docker-compose.yml.

Без этой переменной в контейнере ollama (при включении PS\_THINK=1 или на длинных методиках) Ollama молча обрежет начало текста на 4096 токенах

