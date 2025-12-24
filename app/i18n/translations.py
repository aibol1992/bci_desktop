TRANSLATIONS = {
    "kz": {
        "app.title": "BCI Cognitive Monitor",
        "lang.label": "Тіл",
        "bool.yes": "Иә",
        "bool.no": "Жоқ",
        "role.student": "Студент",
        "role.teacher": "Мұғалім",
        "source.headset": "EEG гарнитура",
        "source.headset.subtitle": "Emotiv құрылғысын қосу",
        "source.dataset": "Деректер жиыны",
        "source.dataset.subtitle": "Офлайн жазбаларды қолдану",
        "btn.continue": "Жалғастыру",
        "btn.connect": "Қосу",
        "status.connected": "Қосылды",
        "status.disconnected": "Қосылмаған",
        "session": "Сессия: {sec}s",
        "updates": "{n} жаңарту",
        "role_selection.title": "BCI когнитивтік мониторинг жүйесі",
        "role_selection.subtitle": "Жалғастыру үшін дереккөзді және рөлді таңдаңыз",
        "role.student.subtitle": "Үйренуші көрінісі",
        "role.teacher.subtitle": "Бақылау тақтасы",
        "hint.select_both": "Әр бөлімнен бір нұсқаны таңдаңыз",
        "warning.missing_selection.title": "Таңдау жоқ",
        "warning.missing_selection.body": "Дереккөз бен рөлді бірге таңдаңыз.",

        "monitor.title": "Cortex және гарнитура мониторы",
        "monitor.cortex.connected": "Cortex: ✅ Қосылды",
        "monitor.cortex.disconnected": "Cortex: ❌ Қосылмаған",
        "monitor.headset": "Гарнитура: {status}",
        "monitor.headset.unknown": "—",
        "monitor.headset.found": "✅ Табылды",
        "monitor.headset.not_found": "❌ Табылмады",
        "monitor.btn.connect": "Cortex-ке қосылу",
        "monitor.btn.query": "Гарнитураларды сұрау",
        "monitor.log.selected_source": "Таңдалған дереккөз: {source}, рөл: {role}",
        "monitor.log.cortex_url": "Cortex URL: {url}",
        "monitor.log.click_connect": "Бастау үшін '{btn}' батырмасын басыңыз.",
        "monitor.log.client_id": "CLIENT_ID бар: {present}",
        "monitor.log.client_secret": "CLIENT_SECRET бар: {present}",
        "monitor.log.connect_pressed": "[UI] Қосу батырмасы басылды.",
        "monitor.log.connect_failed": "[UI-ERROR] connect() сәтсіз: {error}",
        "monitor.log.query_failed": "[UI-ERROR] query_headsets() сәтсіз: {error}",
        "monitor.log.status": "[STATUS] connected={ok}",
        "monitor.log.rpc_ok": "[RPC] id={id} нәтижесі алынды",
        "monitor.log.rpc_error": "[RPC-ERROR] {error}",
        "monitor.log.error": "[ERROR] {error}",
        "monitor.log.access": "[access] {data}",
        "monitor.log.token": "[PIPELINE] Токен OK → гарнитураларды сұрау...",
        "monitor.log.headsets_none": "[HEADSETS] Гарнитура табылмады. Emotiv Launcher байланысын тексеріңіз.",
        "monitor.log.headsets_found": "[HEADSETS] Бірінші гарнитура табылды: {headset}",
        "monitor.log.pipeline_create": "[PIPELINE] Гарнитура үшін сессия құру: {headset_id} ...",
        "monitor.log.pipeline_create_failed": "[PIPELINE-ERROR] create_session сәтсіз: {error}",
        "monitor.log.session": "[SESSION] id={id}, status={status} ✅",
        "monitor.log.pipeline_subscribe": "[PIPELINE] MET (нақты уақыт метрикалары) жазылу...",
        "monitor.log.subscribe_failed": "[PIPELINE-ERROR] subscribe сәтсіз: {error}",
        "monitor.log.subscribed": "[SUBSCRIBED] {data}",
        "monitor.log.waiting_met": "[INFO] MET ағын пакеттерін күту...",
        "monitor.log.dashboard_update_failed": "[UI-ERROR] дэшборд жаңарту сәтсіз: {error}",
        "monitor.log.fallback": "[{event}] {data}",

        "dash.title": "NeuroTeach Analytics",
        "dash.subtitle": "{student} • Нақты уақыттағы когнитивтік мониторинг",
        "dash.learner": "{student} — Үйренуші",
        "dash.role": "Рөлі: {role}",
        "dash.trends": "Когнитивтік трендтер (соңғы минут)",
        "metric.attention": "Зейін",
        "metric.workload": "Жүктеме",
        "metric.drowsiness": "Ұйқышылдық",

        "teacher.title": "NeuroTeach Teacher Panel",
        "teacher.subtitle": "Сыныптық когнитивтік мониторинг және тәуекелдер",
        "teacher.status_title": "Мұғалім статусы",
        "teacher.status.connected": "✅ Бақылау режимі белсенді",
        "teacher.status.disconnected": "❌ Cortex қосылмады",
        "teacher.attention_trend": "Зейін тренді",
        "teacher.workload_trend": "Жүктеме тренді",
        "teacher.student_distribution": "Студенттер үлестірілімі",
        "teacher.student_status": "Студенттердің статусы",
        "teacher.alert.body": "⚠️ 2 студентте назар төмендеді. Қысқа үзіліс ұсыныңыз.",
        "teacher.alert.low_attention": "⚠️ Жалпы зейін төмендеп кетті. Қысқа үзіліс ұсыныңыз.",
        "teacher.alert.high_drowsy": "⚠️ Ұйқышылдық жоғары. Демалыс ұсыныңыз.",
        "teacher.dist.focused": "Фокус",
        "teacher.dist.struggling": "Қиындық",
        "teacher.dist.offline": "Офлайн",
        "teacher.status.active": "Қалыпты",
        "teacher.status.attention": "Назар қажет",
        "teacher.status.offline": "Қосылмаған",

        "insights.title": "Ұсыныстар және талдау",
        "insights.needs_attention": "Назар қажет • Әрекет ету",
        "insights.stable": "Тұрақты",
        "alert.none": "Ескерту жоқ.",
        "alert.attention_drop": "⚠️ Зейін төмендеді! Қысқа үзіліс жаса.",
        "alert.drowsy_high": "⚠️ Ұйқышылдық жоғары. Үзіліс жасаған дұрыс.",

        "insight.low_attention": (
            "• Шұғыл әрекет ұсынылады\n"
            "Зейін төмен: {att}%\n"
            "5 минут үзіліс жаса\n"
            "Кедергілерді азайт\n"
            "Қайтып келгенде жеңіл тапсырмадан баста"
        ),
        "insight.high_drowsy": (
            "• Шұғыл әрекет ұсынылады\n"
            "Ұйқышылдық жоғары: {dr}%\n"
            "Орныңнан тұрып созыл\n"
            "Су іш\n"
            "2–3 минут жүріп кел"
        ),
        "insight.stable_text": (
            "• Жағдай тұрақты\n"
            "Жалғастыра бер\n"
            "Ыңғайлы қарқынды сақта\n"
            "Шаршасаң — қысқа үзіліс"
        ),
    },

    "ru": {
        "app.title": "BCI Cognitive Monitor",
        "lang.label": "Язык",
        "bool.yes": "Да",
        "bool.no": "Нет",
        "role.student": "Студент",
        "role.teacher": "Преподаватель",
        "source.headset": "EEG гарнитура",
        "source.headset.subtitle": "Подключить устройство Emotiv",
        "source.dataset": "Датасет",
        "source.dataset.subtitle": "Использовать офлайн записи",
        "btn.continue": "Продолжить",
        "btn.connect": "Подключить",
        "status.connected": "Подключено",
        "status.disconnected": "Отключено",
        "session": "Сессия: {sec}s",
        "updates": "{n} обновлений",
        "role_selection.title": "Система когнитивного мониторинга BCI",
        "role_selection.subtitle": "Выберите источник данных и роль пользователя, чтобы продолжить",
        "role.student.subtitle": "Режим ученика",
        "role.teacher.subtitle": "Панель мониторинга",
        "hint.select_both": "Пожалуйста, выберите вариант в каждом разделе",
        "warning.missing_selection.title": "Нет выбора",
        "warning.missing_selection.body": "Выберите и источник данных, и роль.",

        "monitor.title": "Монитор Cortex и гарнитуры",
        "monitor.cortex.connected": "Cortex: ✅ Подключено",
        "monitor.cortex.disconnected": "Cortex: ❌ Отключено",
        "monitor.headset": "Гарнитура: {status}",
        "monitor.headset.unknown": "—",
        "monitor.headset.found": "✅ Найдена",
        "monitor.headset.not_found": "❌ Не найдена",
        "monitor.btn.connect": "Подключиться к Cortex",
        "monitor.btn.query": "Запросить гарнитуры",
        "monitor.log.selected_source": "Выбран источник: {source}, роль: {role}",
        "monitor.log.cortex_url": "Cortex URL: {url}",
        "monitor.log.click_connect": "Нажмите '{btn}', чтобы начать.",
        "monitor.log.client_id": "CLIENT_ID есть: {present}",
        "monitor.log.client_secret": "CLIENT_SECRET есть: {present}",
        "monitor.log.connect_pressed": "[UI] Нажата кнопка подключения.",
        "monitor.log.connect_failed": "[UI-ERROR] connect() не удалось: {error}",
        "monitor.log.query_failed": "[UI-ERROR] query_headsets() не удалось: {error}",
        "monitor.log.status": "[STATUS] connected={ok}",
        "monitor.log.rpc_ok": "[RPC] id={id} результат получен",
        "monitor.log.rpc_error": "[RPC-ERROR] {error}",
        "monitor.log.error": "[ERROR] {error}",
        "monitor.log.access": "[access] {data}",
        "monitor.log.token": "[PIPELINE] Токен OK → запрос гарнитур...",
        "monitor.log.headsets_none": "[HEADSETS] Гарнитуры не найдены. Проверьте Emotiv Launcher.",
        "monitor.log.headsets_found": "[HEADSETS] Первая гарнитура найдена: {headset}",
        "monitor.log.pipeline_create": "[PIPELINE] Создание сессии для гарнитуры={headset_id} ...",
        "monitor.log.pipeline_create_failed": "[PIPELINE-ERROR] create_session не удалось: {error}",
        "monitor.log.session": "[SESSION] id={id}, status={status} ✅",
        "monitor.log.pipeline_subscribe": "[PIPELINE] Подписка на MET (метрики в реальном времени)...",
        "monitor.log.subscribe_failed": "[PIPELINE-ERROR] subscribe не удалось: {error}",
        "monitor.log.subscribed": "[SUBSCRIBED] {data}",
        "monitor.log.waiting_met": "[INFO] Ожидание пакетов MET...",
        "monitor.log.dashboard_update_failed": "[UI-ERROR] обновление дашборда не удалось: {error}",
        "monitor.log.fallback": "[{event}] {data}",

        "dash.title": "NeuroTeach Analytics",
        "dash.subtitle": "{student} • Мониторинг когнитивных показателей в реальном времени",
        "dash.learner": "{student} — Ученик",
        "dash.role": "Роль: {role}",
        "dash.trends": "Когнитивные тренды (за минуту)",
        "metric.attention": "Внимание",
        "metric.workload": "Нагрузка",
        "metric.drowsiness": "Сонливость",

        "teacher.title": "NeuroTeach Teacher Panel",
        "teacher.subtitle": "Когнитивный мониторинг класса и риски",
        "teacher.status_title": "Статус преподавателя",
        "teacher.status.connected": "✅ Режим наблюдения активен",
        "teacher.status.disconnected": "❌ Cortex не подключен",
        "teacher.attention_trend": "Тренд внимания",
        "teacher.workload_trend": "Тренд нагрузки",
        "teacher.student_distribution": "Распределение студентов",
        "teacher.student_status": "Статусы студентов",
        "teacher.alert.body": "⚠️ У 2 студентов снижено внимание. Предложите короткий перерыв.",
        "teacher.alert.low_attention": "⚠️ Общее внимание снижается. Предложите короткий перерыв.",
        "teacher.alert.high_drowsy": "⚠️ Сонливость высокая. Предложите паузу.",
        "teacher.dist.focused": "Фокус",
        "teacher.dist.struggling": "Сложности",
        "teacher.dist.offline": "Офлайн",
        "teacher.status.active": "Норма",
        "teacher.status.attention": "Нужно внимание",
        "teacher.status.offline": "Отключен",

        "insights.title": "Рекомендации и инсайты",
        "insights.needs_attention": "Требует внимания • Действовать",
        "insights.stable": "Стабильно",
        "alert.none": "Нет предупреждений.",
        "alert.attention_drop": "⚠️ Падение внимания! Сделайте короткий перерыв.",
        "alert.drowsy_high": "⚠️ Высокая сонливость. Лучше сделать паузу.",

        "insight.low_attention": (
            "• Рекомендуется немедленное действие\n"
            "Низкое внимание: {att}%\n"
            "Сделайте перерыв 5 минут\n"
            "Уберите отвлекающие факторы\n"
            "Вернувшись, начните с простых задач"
        ),
        "insight.high_drowsy": (
            "• Рекомендуется немедленное действие\n"
            "Критично: Сонливость {dr}%\n"
            "Встаньте и потянитесь\n"
            "Выпейте воды\n"
            "Пройдитесь 2–3 минуты"
        ),
        "insight.stable_text": (
            "• Стабильно\n"
            "Продолжайте\n"
            "Держите комфортный темп\n"
            "Если устали — короткий перерыв"
        ),
    },

    "en": {
        "app.title": "BCI Cognitive Monitor",
        "lang.label": "Language",
        "bool.yes": "Yes",
        "bool.no": "No",
        "role.student": "Student",
        "role.teacher": "Teacher",
        "source.headset": "EEG Headset",
        "source.headset.subtitle": "Connect Emotiv device",
        "source.dataset": "Dataset",
        "source.dataset.subtitle": "Use offline recordings",
        "btn.continue": "Continue",
        "btn.connect": "Connect",
        "status.connected": "Connected",
        "status.disconnected": "Disconnected",
        "session": "Session: {sec}s",
        "updates": "{n} updates",
        "role_selection.title": "BCI Cognitive Monitoring System",
        "role_selection.subtitle": "Select data source and user role to continue",
        "role.student.subtitle": "Learner view",
        "role.teacher.subtitle": "Monitoring dashboard",
        "hint.select_both": "Please select an option from each section",
        "warning.missing_selection.title": "Missing selection",
        "warning.missing_selection.body": "Please select both data source and role.",

        "monitor.title": "Cortex & Headset Monitor",
        "monitor.cortex.connected": "Cortex: ✅ Connected",
        "monitor.cortex.disconnected": "Cortex: ❌ Disconnected",
        "monitor.headset": "Headset: {status}",
        "monitor.headset.unknown": "—",
        "monitor.headset.found": "✅ Found",
        "monitor.headset.not_found": "❌ Not found",
        "monitor.btn.connect": "Connect to Cortex",
        "monitor.btn.query": "Query Headsets",
        "monitor.log.selected_source": "Selected source: {source}, role: {role}",
        "monitor.log.cortex_url": "Cortex URL: {url}",
        "monitor.log.click_connect": "Click '{btn}' to start.",
        "monitor.log.client_id": "CLIENT_ID present: {present}",
        "monitor.log.client_secret": "CLIENT_SECRET present: {present}",
        "monitor.log.connect_pressed": "[UI] Connect button pressed.",
        "monitor.log.connect_failed": "[UI-ERROR] connect() failed: {error}",
        "monitor.log.query_failed": "[UI-ERROR] query_headsets() failed: {error}",
        "monitor.log.status": "[STATUS] connected={ok}",
        "monitor.log.rpc_ok": "[RPC] id={id} result received",
        "monitor.log.rpc_error": "[RPC-ERROR] {error}",
        "monitor.log.error": "[ERROR] {error}",
        "monitor.log.access": "[access] {data}",
        "monitor.log.token": "[PIPELINE] Token OK → querying headsets...",
        "monitor.log.headsets_none": "[HEADSETS] None found. Check Emotiv Launcher connection.",
        "monitor.log.headsets_found": "[HEADSETS] Found first headset: {headset}",
        "monitor.log.pipeline_create": "[PIPELINE] Creating session for headset={headset_id} ...",
        "monitor.log.pipeline_create_failed": "[PIPELINE-ERROR] create_session failed: {error}",
        "monitor.log.session": "[SESSION] id={id}, status={status} ✅",
        "monitor.log.pipeline_subscribe": "[PIPELINE] Subscribing to MET (real-time metrics)...",
        "monitor.log.subscribe_failed": "[PIPELINE-ERROR] subscribe failed: {error}",
        "monitor.log.subscribed": "[SUBSCRIBED] {data}",
        "monitor.log.waiting_met": "[INFO] Waiting for MET stream packets...",
        "monitor.log.dashboard_update_failed": "[UI-ERROR] dashboard update failed: {error}",
        "monitor.log.fallback": "[{event}] {data}",

        "dash.title": "NeuroTeach Analytics",
        "dash.subtitle": "{student} • Real-time cognitive monitoring",
        "dash.learner": "{student} — Learner",
        "dash.role": "Role: {role}",
        "dash.trends": "Cognitive Trends (last minute)",
        "metric.attention": "Attention",
        "metric.workload": "Workload",
        "metric.drowsiness": "Drowsiness",

        "teacher.title": "NeuroTeach Teacher Panel",
        "teacher.subtitle": "Classwide cognitive monitoring and risk signals",
        "teacher.status_title": "Teacher status",
        "teacher.status.connected": "✅ Monitoring mode active",
        "teacher.status.disconnected": "❌ Cortex disconnected",
        "teacher.attention_trend": "Attention trend",
        "teacher.workload_trend": "Workload trend",
        "teacher.student_distribution": "Student distribution",
        "teacher.student_status": "Student status",
        "teacher.alert.body": "⚠️ Attention dropped for 2 students. Suggest a short break.",
        "teacher.alert.low_attention": "⚠️ Overall attention is dropping. Suggest a short break.",
        "teacher.alert.high_drowsy": "⚠️ Drowsiness is high. Suggest a pause.",
        "teacher.dist.focused": "Focused",
        "teacher.dist.struggling": "Struggling",
        "teacher.dist.offline": "Offline",
        "teacher.status.active": "Stable",
        "teacher.status.attention": "Needs attention",
        "teacher.status.offline": "Disconnected",

        "insights.title": "Recommendations & Insights",
        "insights.needs_attention": "Needs attention • Take action",
        "insights.stable": "Stable",
        "alert.none": "No alerts.",
        "alert.attention_drop": "⚠️ Attention drop detected! Take a short break.",
        "alert.drowsy_high": "⚠️ Drowsiness is high. Consider a short break.",

        "insight.low_attention": (
            "• Immediate Action Recommended\n"
            "Low attention: {att}%\n"
            "Take a 5-minute break\n"
            "Reduce distractions\n"
            "When returning, start with easier tasks"
        ),
        "insight.high_drowsy": (
            "• Immediate Action Recommended\n"
            "Critical: Drowsiness {dr}%\n"
            "Stand up and stretch\n"
            "Drink water\n"
            "Short walk (2–3 minutes)"
        ),
        "insight.stable_text": (
            "• Looks stable\n"
            "Keep going\n"
            "Maintain comfortable pace\n"
            "If you feel tired, take a short break"
        ),
    },
}
