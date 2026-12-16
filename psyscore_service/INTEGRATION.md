# PsyScore service — интеграция с MindCheck

Сервис `psyscore` (FastAPI, порт **8000**) превращает текст методики + «конструктор формы» в Python-код подсчёта, проверяет его автопроверками и после утверждения психологом считает баллы на CPU за миллисекунды. Внутри — тот же `pipeline.py`, что работает в Kaggle (не изменён).

```
frontend (:3000) ──> main (Ktor, :1488) ──> psyscore (:8000) ──> ollama (:11434/v1)
                         └─ /score ─ студенты (много запросов, Ollama не трогается)
```
Тома: `/data/ps_out` (результаты генерации, отчёты, сырые ответы LLM), `/data/ps_registry` (утверждённые методики). Фрагмент compose — `docker-compose.psyscore.yml`; env: `PS_BACKEND` (`openai`|`mock`), `PS_API_BASE`, `PS_MODEL`, `PS_THINK`, `PS_N_RANDOM`.

## Схема окна ввода (фронт)
1. Психолог загружает `.docx`/`.pdf` → `POST /parse` → в окно редактирования приходит `text`, `char_count`, `limit`, `warnings`. Старый `.doc` не поддерживается: вернётся подсказка пересохранить в `.docx` или вставить текст вручную.
2. Психолог правит текст (оставляет правила подсчёта и ключ, убирает лишнее; при `too_long` сокращает до 30 000 символов) и заполняет конструктор формы (число пунктов, допустимые ответы, кодировка, выходные ключи).
3. `POST /generate` → `job_id`. Фронт опрашивает `GET /jobs/{job_id}` раз в 3–5 с. Генерация идёт минуты (три версии кода + проверки); одновременно выполняется одна генерация, остальные ждут в очереди.
4. Когда `status = done`, фронт показывает `GET /reports/{test_id}` (HTML-отчёт: автопроверки, таблица влияния пунктов, контрольные случаи для ручной сверки) во фрейме.
5. Психолог решает: `POST /decide/{test_id}`. После `accept_beta` методика доступна студентам через `POST /score/{test_id}`; `POST /rollback/{test_id}` снимает её.

## Разграничение ответственности
Пайплайн проверяет, что **код соответствует введённому тексту** (согласие трёх независимых версий, отсутствие сбоев, граничные значения, обнаружение обрезки ответа модели). Он **не проверяет опечатки и ошибки самой методики** (напр., пропущенный пункт в ключе, неверная нормировка): за содержание текста и итоговое решение отвечает психолог. Статус принятой методики — всегда «бета». Вердикты: `GREEN` — версии совпали полностью, `YELLOW` — большинство совпало, `RED` — согласия нет / рабочих версий меньше двух / ответ модели обрезан (принять можно только с `force=true`).

## Эндпоинты

### GET /health
```json
{"status":"ok","backend":"openai","model":"qwen3:14b","registry_tests":2,"jobs_active":0}
```

### POST /parse (multipart, поле `file`)
Ответ:
```json
{"text":"| Шкала | Пункты |\n|---|---|\n...","char_count":8421,"limit":30000,"too_long":false,
 "warnings":[],"ok":true}
```
Для `.doc`: `{"ok":false,"text":"","warnings":["Старый формат .doc не поддерживается. ... сохраните как .docx ..."], ...}`. Файл > 15 МБ → 413.

### POST /generate (202)
```json
{"test_id":"beck_2026","title":"Опросник депрессии Бека","n_items":13,
 "domains":[[0,1,2,3],[0,1,2,3],[0,1,2,3],[0,1,2,3],[0,1,2,3],[0,1,2,3],[0,1,2,3],[0,1,2],[0,1,2,3],[0,1,2,3],[0,1,2,3],[0,1,2,3],[0,1,2,3]],
 "encoding":"answers[i-1] — баллы за выбранное утверждение в группе i: А=0, Б=1, В=2, Г=3",
 "outputs":{"total":"сумма баллов","level":"0 — до 10; 1 — 20–24; 2 — от 25"},
 "ambiguous_outputs":[],
 "text":"<отредактированный психологом текст методики>"}
```
Вместо `domains` можно один `domain: [0,1,2,3]` (ровно одно из двух). `test_id` необязателен (a-z0-9_-, 3–64) — иначе сгенерируется `t_xxxxxxxx`. Необязательное `versions` (по умолчанию `"D,B,C"`).
Ответ: `{"job_id":"3f9a1c7d2b10","test_id":"beck_2026","status":"queued"}`. Ошибки валидации — 422 с пояснением.

### GET /jobs/{job_id}
```json
{"job_id":"3f9a1c7d2b10","test_id":"beck_2026","status":"done",
 "result":{"verdict":"YELLOW","verdict_before_repair":"YELLOW","selected":"vD","versions":["vD","vB","vC","vR"],
  "clusters":[["vD","vB","vR"],["vC"]],"checks":[["Код выполняется без ошибок на всех входах",true],["Нет обрезки ответов по лимиту токенов",true]],
  "errors":{},"truncated":[],"n_inputs":1190,"n_adversarial":210,"seconds":412,"model":"qwen3:14b","report_url":"/reports/beck_2026"}}
```
`status`: `queued | running | done | failed` (при `failed` есть поле `error`). `errors` — причины сбоя по версиям (в т.ч. `"обрезано по лимиту токенов"`); `truncated` — версии с обрезанным ответом.

### GET /reports/{test_id}
`text/html` — самодостаточный отчёт (404, если генерации ещё не было).

### POST /decide/{test_id}
`{"decision":"accept_beta"}` | `{"decision":"reject"}` | `{"decision":"regenerate"}` (+ `"force":true` для принятия при `RED`, если есть выбранная версия).
`accept_beta` → `{"test":"beck_2026","decision":"accept_beta","status":"beta","version":"vD","verdict":"YELLOW","model":"qwen3:14b","date":"2026-12-09T14:03:11","text_sha256":"...","forced":false}`. `regenerate` запускает новую генерацию по сохранённому запросу и возвращает `{"job_id":...}`. 409 — генерация не завершена / нет рабочей версии / `RED` без `force`.

### POST /rollback/{test_id}
`{"test_id":"beck_2026","status":"rolled_back"}` (404, если методики нет в реестре).

### POST /score/{test_id}
Запрос: `{"answers":[0,1,2,0,1,0,3,1,0,2,1,0,1]}` — ровно `n_items` значений из допустимых для пункта.
```json
{"test_id":"beck_2026","result":{"total":12,"level":-1}}
```
Только CPU, без обращения к Ollama; код кешируется и выполняется в ограниченном окружении (белый список импортов, без `open/eval/exec`). 404 — методика не утверждена; 422 — неверная длина/значения.

## Kotlin (Ktor HttpClient, фрагменты)
```kotlin
val http = HttpClient(CIO) { install(ContentNegotiation) { json(Json { ignoreUnknownKeys = true }) }
    install(HttpTimeout) { requestTimeoutMillis = 30_000 } }
val ps = System.getenv("PSYSCORE_URL") ?: "http://psyscore:8000"

@Serializable data class ParseResp(val text: String, @SerialName("char_count") val charCount: Int, val limit: Int,
    @SerialName("too_long") val tooLong: Boolean, val warnings: List<String>, val ok: Boolean)
suspend fun parse(name: String, bytes: ByteArray): ParseResp = http.post("$ps/parse") {
    setBody(MultiPartFormDataContent(formData { append("file", bytes, Headers.build {
        append(HttpHeaders.ContentDisposition, "filename=\"$name\"") }) })) }.body()

@Serializable data class GenerateReq(@SerialName("test_id") val testId: String? = null, val title: String,
    @SerialName("n_items") val nItems: Int, val domain: List<Int>? = null, val domains: List<List<Int>>? = null,
    val encoding: String, val outputs: Map<String, String>,
    @SerialName("ambiguous_outputs") val ambiguousOutputs: List<String> = emptyList(), val text: String)
@Serializable data class JobRef(@SerialName("job_id") val jobId: String, @SerialName("test_id") val testId: String, val status: String)
suspend fun generate(r: GenerateReq): JobRef = http.post("$ps/generate") { contentType(ContentType.Application.Json); setBody(r) }.body()

@Serializable data class ScoreReq(val answers: List<Int>)
@Serializable data class ScoreResp(@SerialName("test_id") val testId: String, val result: Map<String, JsonPrimitive>)
suspend fun score(testId: String, a: List<Int>): ScoreResp = http.post("$ps/score/$testId") {
    contentType(ContentType.Application.Json); setBody(ScoreReq(a)) }.body()
```
Рекомендации: опрос `/jobs` — раз в 3–5 с с таймаутом ~30 мин; `/score` вызывайте из `main` (не напрямую с фронта), значения результата читайте как `JsonPrimitive` (числа бывают целыми и дробными).

## Ограничения v1
Одна генерация одновременно (очередь в памяти процесса: после перезапуска незавершённая задача помечается `failed`); текст методики ≤ 30 000 символов; методики с открытыми текстовыми вопросами не поддерживаются; авторизации в сервисе нет — держите его во внутренней сети compose.
