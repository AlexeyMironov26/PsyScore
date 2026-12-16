# Данные PsyScore (корпус из 11 методик)
tests/<id>/text.txt — текст методики (чистый Markdown), tests/<id>/meta.json — «конструктор формы»: n_items, domain|domains, encoding, outputs, thresholds (только для оценки), ambiguous_outputs, notes.
Готовы к автооценке (11): balashova, bass_darki, cesd, davydov, eysenck, anxiety_rt_lt, beck, chertova_duzhina, bass_darki_v2, rogers, mendelevich.
kapustina — **T3**: полный текст из 53-страничного PDF, но без meta.json и без GOLD_SRC (открытые текстовые вопросы выходят за рамки v1); пайплайн её пропускает.
Эталон (для оценки пайплайна, не для решения) — GOLD_SRC в gold_registry.py. score(answers) у всех методик принимает ровно один аргумент.
Тексты rogers, mendelevich, kapustina извлечены из оригиналов (.docx/.pdf), chertova_duzhina — из оригинала .doc. Остальные — из ранее подготовленных text.txt.
Опечатки исходных методик пайплайн не исправляет: он проверяет соответствие кода тексту. Известные неоднозначности источников — в meta.json → notes.
